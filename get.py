import json,sys,urllib.request,re,subprocess
repo,pat=sys.argv[1:3]; d=json.load(urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}/tree/main?recursive=1')); g=[(x['path'],x['size']) for x in d if x['path'].endswith('.gguf')]
print([(p,round(s/1e9,1)) for p,s in g]); f=[p for p,s in g if re.search(pat,p) and 'mmproj' not in p and 'mtp' not in p.lower()]; print('take',f[0]); subprocess.check_call(['curl','-sL','--retry','5','-o','m.gguf',f'https://huggingface.co/{repo}/resolve/main/{f[0]}'])
