# Winky: colors `ls` / `dir` like Linux's ls: folders bold blue, links cyan,
# programs green, archives red, pictures and videos magenta, audio cyan.
# PowerShell 7.2+ has $PSStyle.FileInfo for this; Windows PowerShell 5.1 gets
# a copy of its usual file table whose Name column is colored.
try {
  $global:__winky_ext = @{}
  foreach ($x in '.exe', '.com', '.bat', '.cmd', '.ps1', '.msi', '.vbs', '.sh') { $global:__winky_ext[$x] = '1;32' }
  foreach ($x in '.zip', '.7z', '.rar', '.tar', '.gz', '.tgz', '.bz2', '.xz', '.zst', '.cab', '.jar', '.nupkg', '.iso', '.deb', '.rpm') { $global:__winky_ext[$x] = '1;31' }
  foreach ($x in '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tif', '.tiff', '.heic', '.psd', '.mp4', '.mkv', '.avi', '.mov', '.webm', '.wmv', '.m4v') { $global:__winky_ext[$x] = '1;35' }
  foreach ($x in '.mp3', '.wav', '.flac', '.ogg', '.m4a', '.aac', '.wma', '.opus') { $global:__winky_ext[$x] = '36' }
  $e = [char]27
  if ($PSVersionTable.PSVersion -ge [version]'7.2') {
    $PSStyle.FileInfo.Directory = "$e[1;34m"
    $PSStyle.FileInfo.SymbolicLink = "$e[1;36m"
    $PSStyle.FileInfo.Executable = "$e[1;32m"
    foreach ($k in $global:__winky_ext.Keys) { $PSStyle.FileInfo.Extension[$k] = "$e[$($global:__winky_ext[$k])m" }
  } else {
    function global:__winky_name($i) {
      $c = if ($i.LinkType) { '1;36' } elseif ($i.PSIsContainer) { '1;34' } else { $global:__winky_ext[$i.Extension.ToLowerInvariant()] }
      if ($c) { "$([char]27)[$($c)m$($i.Name)$([char]27)[0m" } else { $i.Name }
    }
    $f = Join-Path ([IO.Path]::GetTempPath()) 'winky-ls-1.format.ps1xml'
    $xml = @'
<?xml version="1.0" encoding="utf-8"?>
<Configuration>
  <SelectionSets>
    <SelectionSet>
      <Name>WinkyFileSystemTypes</Name>
      <Types>
        <TypeName>System.IO.DirectoryInfo</TypeName>
        <TypeName>System.IO.FileInfo</TypeName>
      </Types>
    </SelectionSet>
  </SelectionSets>
  <ViewDefinitions>
    <View>
      <Name>children</Name>
      <ViewSelectedBy><SelectionSetName>WinkyFileSystemTypes</SelectionSetName></ViewSelectedBy>
      <GroupBy>
        <PropertyName>PSParentPath</PropertyName>
        <CustomControl>
          <CustomEntries>
            <CustomEntry>
              <CustomItem>
                <Frame>
                  <LeftIndent>4</LeftIndent>
                  <CustomItem>
                    <Text>Directory: </Text>
                    <ExpressionBinding>
                      <ScriptBlock>$_.PSParentPath.Replace("Microsoft.PowerShell.Core\FileSystem::", "")</ScriptBlock>
                    </ExpressionBinding>
                    <NewLine/>
                  </CustomItem>
                </Frame>
              </CustomItem>
            </CustomEntry>
          </CustomEntries>
        </CustomControl>
      </GroupBy>
      <TableControl>
        <TableHeaders>
          <TableColumnHeader><Label>Mode</Label><Width>7</Width><Alignment>left</Alignment></TableColumnHeader>
          <TableColumnHeader><Label>LastWriteTime</Label><Width>25</Width><Alignment>right</Alignment></TableColumnHeader>
          <TableColumnHeader><Label>Length</Label><Width>14</Width><Alignment>right</Alignment></TableColumnHeader>
          <TableColumnHeader><Label>Name</Label></TableColumnHeader>
        </TableHeaders>
        <TableRowEntries>
          <TableRowEntry>
            <Wrap/>
            <TableColumnItems>
              <TableColumnItem><PropertyName>Mode</PropertyName></TableColumnItem>
              <TableColumnItem><ScriptBlock>[String]::Format("{0,10}  {1,8}", $_.LastWriteTime.ToString("d"), $_.LastWriteTime.ToString("t"))</ScriptBlock></TableColumnItem>
              <TableColumnItem><PropertyName>Length</PropertyName></TableColumnItem>
              <TableColumnItem><ScriptBlock>__winky_name $_</ScriptBlock></TableColumnItem>
            </TableColumnItems>
          </TableRowEntry>
        </TableRowEntries>
      </TableControl>
    </View>
  </ViewDefinitions>
</Configuration>
'@
    # Written once; panes that start together then read the same file.
    if (-not (Test-Path -LiteralPath $f) -or (Get-Content -LiteralPath $f -Raw) -ne $xml) {
      Set-Content -LiteralPath $f -Encoding UTF8 -Value $xml -NoNewline
    }
    Update-FormatData -PrependPath $f
  }
  Remove-Variable e, x, k, f, xml -ErrorAction Ignore
} catch {}
