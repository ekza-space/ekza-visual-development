import fs from 'node:fs'
import {resolve} from 'node:path'
const st=process.env.ST ?? resolve('../../../ekza-studio')
const base=st+'/node_modules/.pnpm/'
const {rolldown}=await import(base+fs.readdirSync(base).find(s=>s.startsWith('rolldown@'))+'/node_modules/rolldown/dist/index.mjs')
const lib=st+'/packages/viewport/node_modules/three'
const b=await rolldown({input:'Viewer/app.js',platform:'browser',resolve:{alias:{three:lib}}})
const bundle=await b.generate({format:'iife',minify:true})
const code=bundle.output[0].code
await b.close()
const read=f=>fs.readFileSync(f,'utf8')
const embed=f=>fs.readFileSync(f).toString('base64')
const page=read('Viewer/index.html').replace('{{LOGO}}',()=>embed('../../brand/logo/Wordmark/EKZA-Wordmark-White.svg')).replace('{{GLB}}',()=>embed('Orbit-Kitten.glb')).replace('{{APP}}',()=>code.replaceAll('</script','<\\/script'))
fs.writeFileSync('Orbit-Kitten.html',page+'\n<!--\n'+read(lib+'/LICENSE')+'\n-->\n')
