const params = new URLSearchParams(window.location.search);
const event = params.get("event");
let mediaFiles = [], currentIndex = 0;

if(event){
  fetch(`https://YOUR-BACKEND-URL.cyclic.app/api/${event}`)
    .then(res => res.json())
    .then(files => {
      mediaFiles = files.map(f => `https://YOUR-BACKEND-URL.cyclic.app${f}`);
      const gallery = document.getElementById("gallery");
      mediaFiles.forEach((file,i)=>{
        let el;
        if(file.endsWith(".mp4")){ el=document.createElement("video"); el.src=file; el.controls=false; }
        else{ el=document.createElement("img"); el.src=file; }
        el.addEventListener("click",()=>openLightbox(i));
        gallery.appendChild(el);
      });
    });
}

// Lightbox
const lightbox=document.getElementById("lightbox");
const lightboxMedia=document.getElementById("lightbox-media");
const closeBtn=document.querySelector(".close");
const prevBtn=document.getElementById("prev");
const nextBtn=document.getElementById("next");

function openLightbox(i){ currentIndex=i; showMedia(); lightbox.classList.remove("hidden"); }
function closeLightbox(){ lightbox.classList.add("hidden"); lightboxMedia.innerHTML=""; }
function showMedia(){ lightboxMedia.innerHTML=""; const f=mediaFiles[currentIndex]; let el; if(f.endsWith(".mp4")){ el=document.createElement("video"); el.src=f; el.controls=true; el.autoplay=true; } else{ el=document.createElement("img"); el.src=f; } lightboxMedia.appendChild(el); }
function nextMedia(){ currentIndex=(currentIndex+1)%mediaFiles.length; showMedia(); }
function prevMedia(){ currentIndex=(currentIndex-1+mediaFiles.length)%mediaFiles.length; showMedia(); }

closeBtn.addEventListener("click",closeLightbox);
nextBtn.addEventListener("click",nextMedia);
prevBtn.addEventListener("click",prevMedia);