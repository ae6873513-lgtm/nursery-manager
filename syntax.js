const fs=require('fs');
const files=process.argv.slice(2);
let bad=0;
for(const f of files){
  const s=fs.readFileSync(f,'utf8');
  const re=/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/g;
  let m,i=0;
  while((m=re.exec(s))){
    i++;
    try{ new Function(m[1]); }
    catch(e){ bad++; console.log('SYNTAX FAIL',f,'script#'+i,e.message); }
  }
}
console.log(bad? 'FAILURES '+bad : 'all scripts parse OK');
