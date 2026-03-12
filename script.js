
function sendMessage(){
    let input = document.getElementById("userInput");
    let lang = document.getElementById("lang").value;

    fetch("/chat",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({message:input.value, lang:lang})
    })
    .then(res=>res.json())
    .then(data=>{
        document.getElementById("chat-box").innerHTML += 
        `<div class='user'>${input.value}</div>`;
        document.getElementById("chat-box").innerHTML += 
        `<div class='bot'>${data.reply}</div>`;
        input.value="";
    });
}

function startVoice(){
    let recognition = new webkitSpeechRecognition();
    recognition.lang="en-US";
    recognition.onresult = function(e){
        document.getElementById("userInput").value = e.results[0][0].transcript;
    };
    recognition.start();
}
