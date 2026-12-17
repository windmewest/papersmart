# Windows desktop Word. Require an explicit file and current text selection.
param(
 [Parameter(Mandatory=$true)][string]$File,
 [string]$Expected,
 [string]$Replacement,
 [switch]$Apply,
 [switch]$NoHighlight
)
$ErrorActionPreference = 'Stop'
function Get-PaperSmartWord {
 if ($PSVersionTable.PSEdition -eq 'Desktop') {
  return [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
 }
 if (!('PaperSmart.WordSession' -as [type])) {
  Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
namespace PaperSmart {
 public static class WordSession {
  [DllImport("oleaut32.dll", PreserveSig=false)]
  private static extern void GetActiveObject(ref Guid id, IntPtr reserved,
   [MarshalAs(UnmanagedType.IUnknown)] out object instance);
  public static object Word() {
   object result;
   Guid id = new Guid("000209FF-0000-0000-C000-000000000046");
   GetActiveObject(ref id, IntPtr.Zero, out result);
   return result;
  }
 }
}
'@
 }
 return [PaperSmart.WordSession]::Word()
}
function Get-PaperSmartSelection {
 param($Application,[string]$Path)
 $doc=$Application.ActiveDocument
 $actual=[IO.Path]::GetFullPath($doc.FullName)
 $target=(Resolve-Path -LiteralPath $Path).ProviderPath
 if ($actual -ne $target -or [IO.Path]::GetExtension($actual) -ne '.docx') {throw 'Wrong active document'}
 $selection=$Application.Selection
 if ($selection.Type -ne 2) {throw 'Select plain text first'}
 $range=$selection.Range.Duplicate
 if ($range.StoryType -ne 1 -or $range.Start -eq $range.End) {throw 'Select main text'}
 $value=$range.Text
 $payload=ConvertTo-Json -Compress -InputObject @($actual,$range.Start,$range.End,$value)
 $hasher=[Security.Cryptography.SHA256]::Create()
 try {$hash=[BitConverter]::ToString($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($payload))).Replace('-','')}
 finally {$hasher.Dispose()}
 [PSCustomObject]@{Document=$doc;Range=$range;Text=$value;Fingerprint=$hash}
}
function Set-PaperSmartSelection {
 param($Application,[string]$Path,[string]$Fingerprint,[string]$NewText,[bool]$Highlight)
 $state=Get-PaperSmartSelection $Application $Path
 $doc=$state.Document
 $r=$state.Range
 if ($Fingerprint -cne $state.Fingerprint) {throw 'Selection changed; read again'}
 if ($doc.ReadOnly -or $doc.ProtectionType -ne -1 -or $doc.TrackRevisions) {throw 'Use native protected or tracked editing'}
 if (!$NewText -or $NewText -ceq $state.Text -or $NewText -match '[\x00-\x1f]' -or $state.Text -match '[\x00-\x1f]') {throw 'Only non-empty single-paragraph text changes supported'}
 if ($r.Fields.Count -or $r.InlineShapes.Count -or $r.Footnotes.Count -or $r.Endnotes.Count -or $r.Comments.Count -or $r.Hyperlinks.Count -or $r.ContentControls.Count -or $r.Bookmarks.Count -or $r.Revisions.Count -or $r.OMaths.Count) {throw 'Protected content in selection'}
 if ($r.Paragraphs.Item(1).Range.Fields.Count -or $r.Information(44) -or $r.Information(45)) {throw 'Word fields require native editing'}
 if ($r.Bold -eq 9999999 -or $r.Italic -eq 9999999 -or $r.Font.Size -eq 9999999 -or !$r.Font.Name) {throw 'Mixed styles require native editing'}
 if ($state.Text -match '\{\{quote:|\[\^|@\w|\[\d+' -or $r.Paragraphs.Item(1).Range.Text -match '\{\{quote:') {throw 'Check citations separately'}
 $start=$r.Start
 $Application.UndoRecord.StartCustomRecord('PaperSmart selection')
 try {
  $r.Text=$NewText
  $r.SetRange($start,$start+$NewText.Length)
  if ($r.Text -cne $NewText) {throw 'Unexpected Word text. Check and undo the last edit.'}
  if ($Highlight) {$r.HighlightColorIndex=7}
 } finally {$Application.UndoRecord.EndCustomRecord()}
 [PSCustomObject]@{Start=$r.Start;End=$r.End;Text=$r.Text;Highlighted=$Highlight;Saved=$false}
}
if ($MyInvocation.InvocationName -ne '.') {
 $word=Get-PaperSmartWord
 if ($Apply) {
  Set-PaperSmartSelection $word $File $Expected $Replacement (!$NoHighlight.IsPresent) | ConvertTo-Json
 } else {
  Get-PaperSmartSelection $word $File | Select-Object Text,Fingerprint | ConvertTo-Json
 }
}
