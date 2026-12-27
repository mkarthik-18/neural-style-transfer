"use strict";
const $=id=>document.getElementById(id);
const state={content:null,style:null,result:null,contentURL:null,styleURL:null,resultURL:null,ready:false,busy:false,comparing:false,renderContentURL:null};
function setMessage(text,kind=""){$("message").textContent=text;$("message").className="message "+kind;}
function updateButtons(){
 const strength=Number($("strength").value);
 $("generate").disabled=state.busy||!state.content||!state.style||(strength>0&&!state.ready);
 $("generate").firstChild.textContent=state.busy?"Rendering… ":strength===0?"Render content preview ":"Transfer style ";
 $("compare").disabled=state.busy||!state.result;
 $("download").disabled=state.busy||!state.result;
 $("demo-button").disabled=state.busy;
 $("content-file").disabled=state.busy;$("style-file").disabled=state.busy;
 $("strength").disabled=state.busy;$("resolution").disabled=state.busy;
}
function createImg(url,alt){const img=document.createElement("img");img.src=url;img.alt=alt;return img;}
function clearResult(){
 if(state.resultURL)URL.revokeObjectURL(state.resultURL);
 if(state.renderContentURL)URL.revokeObjectURL(state.renderContentURL);
 state.result=null;state.resultURL=null;state.renderContentURL=null;state.comparing=false;$("compare").textContent="Compare";
 $("canvas").replaceChildren();
 const ph=document.createElement("div");ph.className="placeholder";
 const icon=document.createElement("div");icon.className="frame-icon";
 const h=document.createElement("h3");h.textContent="Your artwork appears here";
 const p=document.createElement("p");p.textContent="Choose your images and intensity, then transfer style.";
 ph.append(icon,h,p);$("canvas").append(ph);$("result-meta").textContent="No image rendered";updateButtons();
}
function setInput(kind,file){
 if(!file||file.size<1||file.size>8*1024*1024)throw Error("Each image must be between 1 byte and 8 MB.");
 if(!["image/jpeg","image/png","image/webp"].includes(file.type))throw Error("Choose a JPEG, PNG or WebP image.");
 const old=state[kind+"URL"];if(old)URL.revokeObjectURL(old);
 state[kind]=file;state[kind+"URL"]=URL.createObjectURL(file);
 $(kind+"-preview").replaceChildren(createImg(state[kind+"URL"],kind+" image preview"));
 $(kind+"-info").textContent=(file.name||kind)+" · "+Math.max(1,Math.round(file.size/1024))+" KB";
 clearResult();setMessage("");updateButtons();
}
for(const kind of ["content","style"]){
 const input=$(kind+"-file"),zone=$(kind+"-zone");
 input.addEventListener("change",()=>{try{if(input.files[0])setInput(kind,input.files[0]);}catch(e){setMessage(e.message,"error");}});
 for(const type of ["dragenter","dragover"])zone.addEventListener(type,e=>{e.preventDefault();if(!state.busy)zone.classList.add("over");});
 for(const type of ["dragleave","drop"])zone.addEventListener(type,e=>{e.preventDefault();zone.classList.remove("over");});
 zone.addEventListener("drop",e=>{if(state.busy)return;try{setInput(kind,e.dataTransfer.files[0]);}catch(err){setMessage(err.message,"error");}});
}
$("demo-button").addEventListener("click",async()=>{
 if(state.busy)return;
 try{
   const urls=["/assets/samples/mountain-lake.jpg","/assets/samples/painted-current.jpg"];
   const blobs=await Promise.all(urls.map(async u=>{const r=await fetch(u);if(!r.ok)throw Error("Demo images unavailable.");return r.blob();}));
   if(state.busy)return;
   setInput("content",new File([blobs[0]],"mountain-lake.jpg",{type:"image/jpeg"}));
   setInput("style",new File([blobs[1]],"painted-current.jpg",{type:"image/jpeg"}));
   setMessage("Original procedural demo images loaded.","success");
 }catch(err){setMessage(err.message,"error");}
});
function settingsChanged(){
 $("strength-value").textContent=$("strength").value+"%";
 $("render-settings").textContent=(Number($("strength").value)===0?"Content preview":"AdaIN")+" · "+$("resolution").value+" px";
 updateButtons();
}
$("strength").addEventListener("input",settingsChanged);$("resolution").addEventListener("change",settingsChanged);
function b64(file){return new Promise((resolve,reject)=>{const reader=new FileReader();reader.onerror=()=>reject(Error("Could not read image."));reader.onload=()=>resolve(String(reader.result).split(",")[1]);reader.readAsDataURL(file);});}
function showResult(){
 $("canvas").replaceChildren();
 if(!state.comparing){
  const img=createImg(state.resultURL,"Generated result");img.className="result-image";$("canvas").append(img);
 }else{
  const group=document.createElement("div");group.className="compare-stage";
  for(const [url,label] of [[state.renderContentURL,"Original content"],[state.resultURL,"Result"]]){
   const f=document.createElement("figure");const cap=document.createElement("figcaption");cap.textContent=label;
   f.append(createImg(url,label),cap);group.append(f);
  }
  $("canvas").append(group);
 }
}
$("generate").addEventListener("click",async()=>{
 if(state.busy||!state.content||!state.style)return;
 const strength=Number($("strength").value)/100,max_edge=Number($("resolution").value);
 state.busy=true;clearResult();updateButtons();setMessage("Processing images locally…");
 const loader=document.createElement("div");loader.className="rendering";
 const spin=document.createElement("div");spin.className="spinner";const p=document.createElement("p");p.textContent="Rendering image. First model load may take longer.";loader.append(spin,p);$("canvas").replaceChildren(loader);
 try{
  const payload={content:await b64(state.content),style:await b64(state.style),strength,max_edge};
  const response=await fetch("/api/transfer",{method:"POST",headers:{"Content-Type":"application/json","X-StyleForge":"1"},body:JSON.stringify(payload)});
  if(!response.ok){let detail;try{detail=(await response.json()).detail;}catch{}throw Error(typeof detail==="string"?detail:"Render failed. Check model setup and inputs.");}
  state.result=await response.blob();state.resultURL=URL.createObjectURL(state.result);state.renderContentURL=URL.createObjectURL(state.content);state.comparing=false;
  const mode=response.headers.get("x-render-mode");
  const dims=response.headers.get("x-output-width")+" × "+response.headers.get("x-output-height");
  $("result-meta").textContent=dims+" px · PNG · "+response.headers.get("x-render-ms")+" ms";
  $("render-settings").textContent=mode==="adain"?"AdaIN · "+strength*100+"% · "+response.headers.get("x-device"):"Content preview · no neural inference";
  showResult();setMessage(mode==="adain"?"Style transfer complete.":"Original content preview rendered; no ML was used.","success");
 }catch(err){clearResult();setMessage(err.message,"error");}
 finally{state.busy=false;updateButtons();}
});
$("compare").addEventListener("click",()=>{if(state.result){state.comparing=!state.comparing;$("compare").textContent=state.comparing?"Result only":"Compare";showResult();}});
$("download").addEventListener("click",()=>{if(state.resultURL){const a=document.createElement("a");a.href=state.resultURL;a.download="styleforge-result.png";a.click();}});
(async()=>{try{
 const r=await fetch("/api/status");if(!r.ok)throw Error("Status unavailable");const data=await r.json();state.ready=!!data.configured;
 $("model-status").classList.add(state.ready?"ready":"warn");$("model-status").lastChild.textContent=state.ready?"Model files ready":"Model setup required";$("setup").hidden=state.ready;
 }catch{$("model-status").classList.add("warn");$("model-status").lastChild.textContent="Status unavailable";$("setup").hidden=false;}
 settingsChanged();})();
