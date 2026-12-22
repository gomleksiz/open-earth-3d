import{NodeIO}from'@gltf-transform/core';import{ALL_EXTENSIONS}from'@gltf-transform/extensions';import{weld,quantize,dedup,prune,textureCompress}from'@gltf-transform/functions';import sharp from'sharp';import fs from'fs';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const n of process.argv.slice(2)){const d=await io.read(`../lm_in/${n}.glb`);const t=d.getRoot().listTextures().map(t=>t.getSize()?.join('x')+' '+t.getMimeType().slice(6)+' '+(t.getImage().length>>10)+'k');
await d.transform(dedup(),weld(),quantize({quantizePosition:15,quantizeNormal:8,quantizeTexcoord:14,quantizeColor:8}),textureCompress({encoder:sharp,targetFormat:'jpeg',quality:82,slots:/^(?!normal).*$/}),prune());
const b=await io.writeBinary(d);fs.writeFileSync(`../lm_out/${n}.glb`,b);console.log(n,(fs.statSync(`../lm_in/${n}.glb`).size/1e6).toFixed(1),'->',(b.length/1e6).toFixed(1),d.getRoot().listExtensionsUsed().map(e=>e.extensionName).join(),t.slice(0,3).join('; '))}
