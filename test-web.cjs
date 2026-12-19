const fs=require('node:fs'), assert=require('node:assert/strict')
const page=fs.readFileSync('play.html','utf8')
const script=page.split('<script>')[1].split('</script>')[0]
const elements={}
const document={querySelector:key=>elements[key]??={textContent:'',getContext:()=>({fillRect(){}})}}
const window={}
let advance
const setInterval=fn=>{advance=fn}
const vm=Function('document','window','setInterval',script+';return vm')(document,window,setInterval)
function key(code){window.onkeydown({code,preventDefault(){}})}
assert.equal(vm.bits(),32)
key('KeyZ')
assert.equal(vm.points(),0)
for(let i=1;i<=5;i++){
  for(let n=0;n<100 && vm.position()<280;n++)advance()
  if(i===1) key('KeyZ')
  else if(i===2) elements.button.onclick()
  else elements.canvas.onpointerdown()
  assert.equal(vm.points(),i)
}
advance()
key('ArrowDown')
assert.equal(vm.points(),0)
assert.equal(vm.position(),80)
console.log('WebAssembly and input handlers OK')
