// Exercise all selectors and display logic with a lightweight DOM substitute.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert')
const script=fs.readFileSync('Explorer.html','utf8').split('<script>')[1].split('</script>')[0]
let points=0
const ctx={beginPath(){},arc(x,y){assert(x>=0&&x<=640&&y>=0&&y<=640);points++},fill(){}}
const nodes={}
const document={getElementById(id){return nodes[id]??={checked:true,value:id==='dataset'?'roll':'0',append(){}}},createElement(){return {querySelector(){return {getContext(){return ctx}}}}}}
const context={document}
vm.runInNewContext(script,context)
for (const [mode,first] of Object.entries({all:'AnchorMap',two:'MERIDIAN',local:'t-SNE',global:'AnchorMap'})){
 nodes[mode].onclick();assert(nodes.ranking.innerHTML.includes('<span>'+first+'</span>'));assert.equal(nodes.ranking.innerHTML.split('class="bar"').length,16);assert.equal(nodes.ranking.innerHTML.split('<span>')[1].split('<')[0],first)
}
for (const k of vm.runInNewContext('Object.keys(d)',context))for(let seed=0;seed<5;seed++){
 nodes.dataset.value=k;nodes.seed.value=String(seed);nodes.seed.onchange()
}
console.log('Passed selectors and canvas data checks.',points,'points drawn.')
