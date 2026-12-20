const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const valid = "http://127.0.0.1:5057/personal/online/return/" + "a".repeat(64);
function run(page, opts={}) {
  const html = fs.readFileSync("docs/"+page+".html","utf8");
  const script = html.match(/<script>\s*\(\(\) => \{\s*\/\/ The return capability[\s\S]*?<\/script>/)[0].replace(/^<script>|<\/script>$/g,"");
  const banner = {hidden:true};
  const link = {hidden:true, addEventListener(e, f){this[e]=f;}};
  const storage=opts.storage||new Map();
  let accepted=false, lang="it", cleaned=null;
  const handlers={};
  vm.runInNewContext(script,{
    URLSearchParams, location:{protocol:opts.protocol||"https:",hostname:opts.host||"builder.sgbh.org",pathname:"/generate.html",search:"",hash:opts.hash||""},
    document:{getElementById:id=>id==="djungoOnlineMode"?banner:link,documentElement:{lang:"it"}},
    history:{replaceState(a,b,c){cleaned=c;}},
    localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)},
    window:{DjungoI18n:{getLanguage:()=>lang},addEventListener:(e,f)=>handlers[e]=f},
    navigator:{language:"it"},confirm:()=>accepted
  });
  return {banner,link,storage,cleaned,accept:()=>accepted=true,english:()=>{lang="en";handlers["djungo-language-changed"]();}};
}
const first=run("generate",{hash:"#djungoReturn="+encodeURIComponent(valid)});
assert.equal(first.banner.hidden,false);
assert.equal(first.link.hidden,false);
assert.equal(first.link.href,valid);
assert.equal(first.cleaned,"/generate.html");
assert.equal(first.link.textContent,"Torna a Djungo Personal");
let canceled=false;
first.link.click({preventDefault(){canceled=true;}});
assert.equal(canceled,true);
first.accept();canceled=false;
first.link.click({preventDefault(){canceled=true;}});
assert.equal(canceled,false);
first.english();
assert.equal(first.link.textContent,"Return to Djungo Personal");
assert.equal(run("review",{storage:first.storage}).link.href,valid);
assert.equal(run("generate").link.hidden,true);
assert.equal(run("generate",{hash:"#djungoReturn="+encodeURIComponent("https://example.com")}).link.hidden,true);
assert.equal(run("generate",{protocol:"http:",host:"127.0.0.1",storage:first.storage}).banner.hidden,true);
console.log("Hosted online return: PASS");
