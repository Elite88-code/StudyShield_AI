// ======================================
// AI Study Blocker - Background Service
// ======================================


let rules = null;


// Load Rules

async function loadRules(){

    const url = chrome.runtime.getURL("rules.json");

    const response = await fetch(url);

    rules = await response.json();

    console.log("Rules Loaded");

}


loadRules();


async function fetchStatus(){
    try {
        const response = await fetch("http://127.0.0.1:5000/status");
        if (!response.ok) {
            console.log("Status fetch failed", response.status);
            return null;
        }
        const data = await response.json();
        if (!data || typeof data.status !== "string") {
            console.log("Status endpoint returned invalid data", data);
            return null;
        }
        return data;
    }
    catch(error){
        console.log("Status fetch error", error);
        return null;
    }
}


// ================================
// Block Page Redirect
// ================================

function blockPage(reason, confidence = ""){

    const url =
        chrome.runtime.getURL("block.html") +
        "?reason=" +
        encodeURIComponent(reason) +
        "&confidence=" +
        confidence;


    chrome.tabs.query(
        {active:true,currentWindow:true},
        function(tabs){

            if(tabs[0]){

                chrome.tabs.update(
                    tabs[0].id,
                    {
                        url:url
                    }
                );

            }

        }
    );

}



// ================================
// Domain Check
// ================================

function checkWebsite(url){


    if(!rules)
        return "WAIT";


    try{


        let domain =
            new URL(url).hostname.toLowerCase();



        // Always Block

        for(let site of rules.always_block){

            if(domain.endsWith(site)){

                return "BLOCK";

            }

        }



        // Always Allow

        for(let site of rules.always_allow){

            if(domain.endsWith(site)){

                return "ALLOW";

            }

        }



        // AI Check

        for(let site of rules.ai_check){

            if(domain.endsWith(site)){

                return "AI";

            }

        }



        return "ALLOW";


    }

    catch{

        return "ALLOW";

    }


}




// ================================
// Receive Message
// ================================


chrome.runtime.onMessage.addListener(

async function(message, sender, sendResponse){

    if(message.type !== "CHECK_SITE"){
        return;
    }

    const statusData = await fetchStatus();
    if(!statusData || statusData.status.toString().toLowerCase() !== "block"){
        console.log("Status not block, skipping enforcement", statusData);
        return;
    }

    let result = checkWebsite(message.url);



        // Normal Block

        if(result === "BLOCK"){


            blockPage(
                "Blocked Website"
            );


            return;

        }



        // AI Required

        if(result === "AI"){



            fetch(
                "http://127.0.0.1:5000/predict",
                {

                method:"POST",

                headers:{

                    "Content-Type":
                    "application/json"

                },

                body:JSON.stringify({

                    title:message.title

                })

                }

            )


            .then(
                response =>
                response.json()
            )


            .then(data=>{


                console.log(data);



                if(
                    data.prediction === "Other"
                ){

                    blockPage(

                        "Entertainment Content",

                        data.confidence

                    );

                }


            })

            .catch(

                error=>
                console.log(error)

            );



        }


    }


);
