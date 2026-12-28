const katex=require('katex');require('katex/contrib/mhchem');
let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{
  const a=JSON.parse(s),out=[],err=[];
  for(const t of a){try{out.push(katex.renderToString(t,{throwOnError:true,strict:'ignore',output:'htmlAndMathml'}))}catch(e){err.push(t+' => '+e.message);out.push(null)}}
  process.stdout.write(JSON.stringify({out,err}));});
