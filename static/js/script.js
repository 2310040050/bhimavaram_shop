// =========================
// NAVBAR SCROLL EFFECT
// =========================

const navbar = document.getElementById("navbar");

window.addEventListener("scroll", () => {

    if(window.scrollY > 80){

        navbar.classList.add("scrolled");

    }

    else{

        navbar.classList.remove("scrolled");

    }

});

// =========================
// MOBILE MENU
// =========================

const menuBtn = document.getElementById("menuBtn");

const nav = document.getElementById("navLinks");

menuBtn.addEventListener("click",()=>{

    nav.classList.toggle("show");

});


// =============================
// ANIMATED COUNTERS
// =============================

const counters = document.querySelectorAll(".counter");

const observer = new IntersectionObserver((entries) => {

    entries.forEach(entry => {

        if(entry.isIntersecting){

            const counter = entry.target;

            const target = +counter.dataset.target;

            let current = 0;

            const increment = Math.max(1, Math.ceil(target / 120));

            const updateCounter = () => {

                current += increment;

                if(current >= target){

                    current = target;

                }

                if(target >= 1000){

                    counter.innerText = current.toLocaleString() + "+";

                }else{

                    counter.innerText = current + "+";

                }

                if(current < target){

                    requestAnimationFrame(updateCounter);

                }

            };

            updateCounter();

            observer.unobserve(counter);

        }

    });

}, {

    threshold:0.5

});

counters.forEach(counter => observer.observe(counter));



// =============================
// SCROLL REVEAL
// =============================

const reveals = document.querySelectorAll(".reveal");

function revealSections(){

    reveals.forEach(section=>{

        const top = section.getBoundingClientRect().top;

        const visible = window.innerHeight - 120;

        if(top < visible){

            section.classList.add("active");

        }

    });

}

window.addEventListener("scroll", revealSections);

revealSections();




/*====================================================
        PREMIUM PROJECT GALLERY
====================================================*/

document.addEventListener("DOMContentLoaded",function(){

const cards=document.querySelectorAll(".premium-project-card");

cards.forEach(card=>{

const mainImage=card.querySelector(".main-gallery-image");

const thumbs=card.querySelectorAll(".gallery-thumb");

thumbs.forEach(thumb=>{

thumb.addEventListener("click",function(){

thumbs.forEach(t=>t.classList.remove("active"));

this.classList.add("active");

mainImage.style.opacity="0";

setTimeout(()=>{

mainImage.src=this.src;

mainImage.style.opacity="1";

},200);

});

});

if(thumbs.length){

thumbs[0].classList.add("active");

}

});

});


/*====================================================
        LIGHTBOX
====================================================*/

document.addEventListener("DOMContentLoaded",function(){

const body=document.body;

const images=document.querySelectorAll(".main-gallery-image");

const lightbox=document.createElement("div");

lightbox.className="lightbox";

lightbox.innerHTML=`

<span class="close-lightbox">&times;</span>

<img class="lightbox-image">

`;

body.appendChild(lightbox);

const lightboxImage=lightbox.querySelector(".lightbox-image");

const closeBtn=lightbox.querySelector(".close-lightbox");

images.forEach(img=>{

img.addEventListener("click",()=>{

lightbox.style.display="flex";

lightboxImage.src=img.src;

});

});

closeBtn.onclick=()=>{

lightbox.style.display="none";

};

lightbox.onclick=(e)=>{

if(e.target===lightbox){

lightbox.style.display="none";

}

};

});


/*====================================================
        AI ESTIMATOR - IMAGE UPLOAD
====================================================*/

document.addEventListener("DOMContentLoaded", () => {

    const dropArea = document.getElementById("dropArea");
    const fileInput = document.getElementById("designImage");

    const preview = document.getElementById("imagePreview");
    const previewImg = document.getElementById("previewImage");
    const removeBtn = document.getElementById("removeImage");

    if (!dropArea || !fileInput) return;

    function showPreview(file){

        if(!file) return;

        const reader = new FileReader();

        reader.onload = function(e){

            previewImg.src = e.target.result;

            preview.style.display = "block";

            dropArea.style.display = "none";

        };

        reader.readAsDataURL(file);

    }

    fileInput.addEventListener("change", function(){

        if(this.files.length){

            showPreview(this.files[0]);

        }

    });

    ["dragenter","dragover"].forEach(event=>{

        dropArea.addEventListener(event,e=>{

            e.preventDefault();

            dropArea.classList.add("drag-active");

        });

    });

    ["dragleave","drop"].forEach(event=>{

        dropArea.addEventListener(event,e=>{

            e.preventDefault();

            dropArea.classList.remove("drag-active");

        });

    });

    dropArea.addEventListener("drop",function(e){

        const files=e.dataTransfer.files;

        if(files.length){

            fileInput.files=files;

            showPreview(files[0]);

        }

    });

    removeBtn.addEventListener("click",()=>{

        fileInput.value="";

        preview.style.display="none";

        dropArea.style.display="flex";

    });

});

/*====================================================
        AI ESTIMATOR - CALCULATE ESTIMATE
====================================================*/

document.addEventListener("DOMContentLoaded", () => {

    const calculateBtn = document.getElementById("calculateEstimate");

    if (!calculateBtn) return;

    calculateBtn.addEventListener("click", async () => {

        const product = document.getElementById("productType").value;
        const material = document.getElementById("material").value;
        const width = document.getElementById("width").value;
        const height = document.getElementById("height").value;
        const quantity = document.getElementById("quantity").value;

        if (!product || !material || !width || !height) {

            console.log("Waiting for required fields...");

            return;

}

        calculateBtn.disabled = true;
        calculateBtn.innerHTML = "⏳ Calculating...";

        try {

            const response = await fetch("/api/calculate-estimate", {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    product: product,

                    material: material,

                    width: width,

                    height: height,

                    quantity: quantity

                })

            });

            const data = await response.json();

            if (!data.success) {

                console.log(data.message);

                calculateBtn.disabled = false;
                calculateBtn.innerHTML = "⚡ Generate Estimate";

                return;

}

            document.getElementById("areaValue").innerHTML =
                data.area.toFixed(2) + " sq.ft";

            document.getElementById("materialValue").innerHTML =
                "₹ " + data.material_cost.toLocaleString();

            document.getElementById("fabricationValue").innerHTML =
                "₹ " + data.fabrication_cost.toLocaleString();

            document.getElementById("paintingValue").innerHTML =
                "₹ " + data.painting_cost.toLocaleString();

            document.getElementById("installationValue").innerHTML =
                "₹ " + data.installation_cost.toLocaleString();

            document.getElementById("grandTotal").innerHTML =
                "₹ " + data.grand_total.toLocaleString();

        }

        catch (error) {

            console.error(error);

            alert("Unable to calculate estimate.");

        }

        calculateBtn.disabled = false;

        calculateBtn.innerHTML = "⚡ Generate Estimate";

    });

});

/*====================================================
        AI ESTIMATOR - AUTO CALCULATE & WHATSAPP
====================================================*/

document.addEventListener("DOMContentLoaded", () => {

    const calculateBtn = document.getElementById("calculateEstimate");

    const whatsappBtn = document.getElementById("whatsappEstimate");

    const autoInputs = [

        "productType",

        "material",

        "width",

        "height",

        "quantity"

    ];

    // -----------------------------------------
    // Auto Calculate
    // -----------------------------------------
    /*
    autoInputs.forEach(id => {

        const element = document.getElementById(id);

        if(element){

            element.addEventListener("change", () => {

                calculateBtn.click();

            });

            element.addEventListener("input", () => {

                calculateBtn.click();

            });

        }

    });
    */

    // -----------------------------------------
    // WhatsApp
    // -----------------------------------------

    whatsappBtn.addEventListener("click", () => {

        const product = document.getElementById("productType").value;

        const material = document.getElementById("material").value;

        const width = document.getElementById("width").value;

        const height = document.getElementById("height").value;

        const quantity = document.getElementById("quantity").value;

        const total = document.getElementById("grandTotal").innerText;

        const area = document.getElementById("areaValue").innerText;

        const message =

`Hello Bhagya Lakshmi Iron Design Works,

I would like an estimate.

Product : ${product}

Material : ${material}

Width : ${width} ft

Height : ${height} ft

Quantity : ${quantity}

Area : ${area}

Estimated Cost : ${total}

Please contact me regarding this design.

Thank You.`;

        const url =

"https://wa.me/919494688877?text=" +

encodeURIComponent(message);

        window.open(url,"_blank");

    });

});


/*====================================================
        DOWNLOAD ESTIMATE PDF
====================================================*/

document.addEventListener("DOMContentLoaded", () => {

    const pdfBtn = document.getElementById("downloadEstimate");

    if (!pdfBtn) return;

    pdfBtn.addEventListener("click", async () => {

        const data = {

            product: document.getElementById("productType").value,

            material: document.getElementById("material").value,

            width: document.getElementById("width").value,

            height: document.getElementById("height").value,

            quantity: document.getElementById("quantity").value,

            area: document.getElementById("areaValue").innerText,

            material_cost: document.getElementById("materialValue").innerText,

            fabrication_cost: document.getElementById("fabricationValue").innerText,

            painting_cost: document.getElementById("paintingValue").innerText,

            installation_cost: document.getElementById("installationValue").innerText,

            grand_total: document.getElementById("grandTotal").innerText

        };

        try{

            const response = await fetch("/download-estimate",{

                method:"POST",

                headers:{

                    "Content-Type":"application/json"

                },

                body:JSON.stringify(data)

            });

            if(!response.ok){

                throw new Error("Failed to generate PDF");

            }

            const blob = await response.blob();

            const url = window.URL.createObjectURL(blob);

            const a = document.createElement("a");

            a.href = url;

            a.download = "Estimate.pdf";

            document.body.appendChild(a);

            a.click();

            a.remove();

            window.URL.revokeObjectURL(url);

        }

        catch(error){

            console.error(error);

            alert("Unable to generate PDF.");

        }

    });

});



