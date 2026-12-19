const fs=require('node:fs')
const bytes=fs.readFileSync('sum.wasm')
const input=[1,2,3,4,5,6,7,8,9,0]
let result
const wasmInstance=new WebAssembly.Instance(new WebAssembly.Module(bytes),{
  env:{prompt:()=>input.shift(),alert:n=>result=n}})
console.log(wasmInstance.exports.S(10))
wasmInstance.exports.run()
if(result!==45||wasmInstance.exports.S(10)!==55)throw Error('wrong sum')
fs.writeFileSync('index.html',`<!doctype html><meta charset="utf-8">
<title>Сумма • WebAssembly</title><style>body{font:20px system-ui;margin:10vh auto;max-width:640px}button{padding:14px;background:#065a51;color:white;border:0;border-radius:10px;font:inherit}</style>
<h1>Сумма чисел</h1><p id="formula"></p>
<button>Ввести числа</button><p>Завершите ввод нулём. Используйте небольшие целые числа.</p>
<script>
const bytes=Uint8Array.from(atob('${bytes.toString('base64')}'),c=>c.charCodeAt(0))
const wasmInstance=new WebAssembly.Instance(new WebAssembly.Module(bytes),{
 env:{prompt:()=>Number(prompt('Целое число (0 — конец)')),alert:x=>alert('Сумма = '+x)}})
document.querySelector('#formula').textContent='S(10) = '+wasmInstance.exports.S(10)
document.querySelector('button').onclick=()=>wasmInstance.exports.run()
</script>`)
