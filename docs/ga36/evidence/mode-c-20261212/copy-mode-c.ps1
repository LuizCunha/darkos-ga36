$ErrorActionPreference='Stop'
$source='\\wsl.localhost\Ubuntu\home\lcunha\ga36-build\mode-c-20261212\mode-c.img'
$target='C:\Users\Luiz Henrique\Desktop\projeto_firmware\ga36-lab\images\modo-c-panel2-20261212\darkos-ga36-panel2-modo-c-20261212.img.partial'
Add-Type -TypeDefinition @'
using System;
using System.IO;
public static class SparseImageCopy {
 public static void Copy(string source,string target) {
  using(var input=File.OpenRead(source))
  using(var output=new FileStream(target,FileMode.Open,FileAccess.Write,FileShare.Read)) {
   output.SetLength(4294967296L); byte[] block=new byte[65536]; long position=0;
   while(true) {
    int n=0,k; while(n<block.Length && (k=input.Read(block,n,block.Length-n))>0)n+=k;
    if(n==0)break;
    bool nonzero=false;for(int i=0;i<n;i++)if(block[i]!=0){nonzero=true;break;}
    if(nonzero){output.Position=position;output.Write(block,0,n);if(position%67108864==0)output.Flush(true);}
    position+=n;
   }
   output.SetLength(position);output.Flush(true);
  }
 }
}
'@
$f=[IO.File]::Open($target,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write);$f.Dispose()
compact.exe /U $target
if($LASTEXITCODE -ne 0){throw 'Cannot clear compression on sparse destination'}
fsutil.exe sparse setflag $target
if($LASTEXITCODE -ne 0){throw 'Cannot mark destination sparse'}
[SparseImageCopy]::Copy($source,$target)
Get-FileHash -LiteralPath $target -Algorithm SHA256
Get-Item -LiteralPath $target | Select-Object Length,Attributes
