document.addEventListener("DOMContentLoaded",()=>{
 const quiz=document.querySelector("#quiz");
 if(quiz)quiz.addEventListener("submit",async e=>{e.preventDefault();let a=[];for(let i=0;i<5;i++){let x=quiz.querySelector(`input[name="q${i}"]:checked`);if(!x){alert("Please answer all questions.");return;}a.push(+x.value)}let kind=document.querySelector("#quiz-kind").value;let r=await fetch(`/api/assessment/${kind}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({answers:a})});let d=await r.json();let box=document.querySelector("#quiz-result");box.classList.remove("hidden");box.innerHTML=`<b>Your score: ${d.score}%</b><p>${d.correct}/${d.total} correct. ${d.message}</p><a href="/roadmap" class="text-link">Refresh my career guidance ↗</a>`;});
 const video=document.querySelector("#preview");
 if(video){
  let stream,recorder,chunks=[],blob;
  const status=document.querySelector("#record-status"),start=document.querySelector("#start-camera"),rec=document.querySelector("#start-record"),stop=document.querySelector("#stop-record"),save=document.querySelector("#save-record");
  start.onclick=async()=>{try{stream=await navigator.mediaDevices.getUserMedia({video:true,audio:true});video.srcObject=stream;rec.disabled=false;status.textContent="Camera and microphone ready. You can start recording.";}catch(e){status.textContent="Could not access camera/microphone. Check browser permissions and use localhost or HTTPS.";}}
  rec.onclick=()=>{chunks=[];recorder=new MediaRecorder(stream);recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};recorder.onstop=()=>{blob=new Blob(chunks,{type:recorder.mimeType||"video/webm"});save.disabled=false;video.srcObject=null;video.src=URL.createObjectURL(blob);video.controls=true;video.muted=false;status.textContent="Recording ready. Preview it, then save.";};recorder.start();rec.disabled=true;stop.disabled=false;status.textContent="Recording in progress...";}
  stop.onclick=()=>{if(recorder&&recorder.state!=="inactive")recorder.stop();stop.disabled=true;rec.disabled=false;}
  save.onclick=async()=>{if(!blob)return;save.disabled=true;let ext=blob.type.includes("mp4")?"mp4":"webm";let fd=new FormData();fd.append("recording",blob,"student_practice."+ext);try{let r=await fetch("/api/recording",{method:"POST",body:fd});let d=await r.json();status.textContent=d.message||d.error;}catch(e){status.textContent="Could not save recording. Check server connection."}finally{save.disabled=false;}}
  window.addEventListener("beforeunload",()=>{if(stream)stream.getTracks().forEach(t=>t.stop())});
 }
 const ta=document.querySelector("#response"),send=document.querySelector("#send-practice");
 if(ta&&send)send.onclick=async()=>{let response=ta.value.trim();if(!response){alert("Enter a reflection first.");return;}let r=await fetch("/api/practice",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({kind:send.dataset.kind,prompt:send.dataset.prompt,response})});let d=await r.json();let box=document.querySelector("#practice-result");box.classList.remove("hidden");box.innerHTML=`<b>Writing feedback score: ${d.score}/100</b><p>${d.feedback}</p><small>${d.note}</small>`;}
});
