'use strict';

class Chat {
    constructor(url) {
        this.url = url;
        this.websocket = this.connect();
        this.chat = document.querySelector("div.chat");
        this.sendButton = document.querySelector("button.send");
        this.inputMessage = document.querySelector("textarea.input");
        this.connectionStatus = document.querySelector("div.connectionStatus")
        
        this.init();
    }
    
    connect() {
        let socket = new WebSocket(this.url);
        socket.addEventListener("open", this);
        socket.addEventListener("close", this);
        socket.addEventListener("message", this);
        return socket;
    }
    
    disconnect() {
        this.websocket.removeEventListener("open", this);
        this.websocket.removeEventListener("close", this);
        this.websocket.removeEventListener("message", this);
    }
    
    init() {
        this.sendButton.addEventListener('click', this);
    }
    
    handleEvent(event) {
        if (event.currentTarget === this.sendButton) {
            if (event.type === "click") {
                this.sendMessage();
            }
        }
        
        else if (event.currentTarget === this.websocket) {
            if (event.type === "open") {
                this.connectionStatus.innerText = "Connected";
                this.connectionStatus.style.color = "green";
            }
            
            else if (event.type === "close") {
                this.connectionStatus.innerText = "Disconnected";
                this.connectionStatus.style.color = "red";
                this.disconnect();
                let intervalID = setInterval(() => {
                    this.websocket = this.connect();
                    if (this.websocket) {
                        clearInterval(intervalID);
                    }
                }, 3000);
            }
            
            else if (event.type === "message") {
                let new_message = event.data;
                this.addNewMessageInChat(new_message);
            }
        }
    }
    
    sendMessage() {
        const text = this.inputMessage.value;
        if (text) {
            this.websocket.send(text);
            //this.inputMessage.value = "";    
        }
    }
    
    addNewMessageInChat(text, ...classes) {
        let message_div = document.createElement('div');
        message_div.classList.add("message");
        message_div.classList.add(...classes);
        message_div.innerText = text;
        this.chat.append(message_div);
        this.chat.scrollTop = this.chat.scrollHeight;
    }
}

let chat = new Chat("ws://127.0.0.1:8000/api/chat");