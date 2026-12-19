const fs=require('node:fs')
const wasm=fs.readFileSync('build/vm.wasm').toString('base64')
fs.writeFileSync('play.html',fs.readFileSync('web.html','utf8').replace('WASM64',wasm))
