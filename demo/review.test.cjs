// Lightweight DOM contract test. Run with node --test demo/review.test.cjs.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'SupportOps.html'),'utf8');
function element(tag){
  return {
    tag, children:[], value:'', selectedIndex:0, offsetTop:0,
    setAttribute(key,v){this[key]=String(v)},
    append(...items){this.children.push(...items)},
    replaceChildren(...items){this.children=items},
    add(item){this.append(item)},
    click(){this.onclick?.()},
    get firstChild(){return this.children[0]},
    querySelector(q){return q==='button'?this.firstChild:this.children.find(c=>c['aria-current']==='true')},
    querySelectorAll(){return this.children},style:{}
  }
}
function openDemo(){
 const els=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],element('div')]));
 const document={createElement:element,getElementById:id=>els[id]};
 vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document, Option:class{},confirm:()=>true});
 return els;
}
test('tour, evidence and correction history',()=>{
 const ui=openDemo();
 assert.equal(ui.queue.children.length,24);
 assert.equal(ui.before.textContent,'infrastructure · high');
 ui.tour.children[1].click();
 assert.match(ui.evidence.textContent,/cosine/);
 ui.tour.children[2].click();assert.match(ui.after.textContent,/critical/);
 ui.tour.children[3].click();assert.equal(ui.category.value,'software');
 ui.category.value='email_calendar';ui.reason.value='Bounced messages';
 ui.decision.onsubmit({preventDefault(){}});
 assert.equal(ui.log.children.length,1);
 ui.filter.selectedIndex=1;ui.filter.onchange();assert.equal(ui.queue.children.length,3);
 ui.metrics.click();assert.match(ui.stats.children[3].textContent,/21 \/ 24/);
 ui.reset.click();assert.equal(ui.log.children.length,0);
});
