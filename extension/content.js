// ======================================
// AI Study Blocker Content Script
// ======================================


function getTitle(){

    let title = document.title;

    if(!title)
        return "";

    return title
        .replace("- YouTube","")
        .trim();

}

function cleanTitle(title){

    title = title
        .replace(" - YouTube", "")
        .replace(" | YouTube", "")
        .replace("YouTube", "")
        .trim();

    return title;

}


function checkPage(){

    const url = window.location.href;
    const isYouTube = window.location.hostname.includes("youtube.com");

    chrome.runtime.sendMessage({

        type:"CHECK_SITE",

        url:url,

        title:isYouTube ? cleanTitle(getTitle()) : ""

    });

}



// Page load

checkPage();



// YouTube SPA navigation detect

let oldTitle = "";


setInterval(()=>{


    let title = document.title;


    if(title !== oldTitle){

        oldTitle = title;


        checkPage();

    }


},2000);