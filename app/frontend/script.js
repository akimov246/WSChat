'use strict';

class Chat {
    constructor(url) {
        this.url = url;
        this.websocket = this.connect();
        this.chat = document.querySelector("div.chat");
        this.sendButton = document.querySelector("button.send");
        this.loginButton = document.querySelector("button.login");
        this.registerButton = document.querySelector("button.register");
        this.inputMessage = document.querySelector("textarea.input");
        this.connectionStatus = document.querySelector("div.connectionStatus");
        this.usernameInput = document.querySelector("input[name='username']");
        this.passwordInput = document.querySelector("input[name='password']");
        this.infoDiv = document.querySelector("div.info");
        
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
        this.connectionStatus.innerText = "Disconnected";
        this.connectionStatus.style.color = "red";
    }
    
    init() {
        this.sendButton.addEventListener('click', this);
        this.loginButton.addEventListener('click', this);
    }
    
    async handleEvent(event) {
        if (event.currentTarget === this.sendButton) {
            if (event.type === "click") {
                this.sendMessage();
            }
        }

        if (event.currentTarget === this.loginButton) {
            if (event.type === "click") {
                this.websocket?.close();
                this.disconnect();
                if (await this.login()) {
                    this.websocket = this.connect();
                }
            }
        }
        
        else if (event.currentTarget === this.websocket) {
            if (event.type === "open") {
                this.connectionStatus.innerText = "Connected";
                this.connectionStatus.style.color = "green";
            }
            
            else if (event.type === "close") {
                this.disconnect();
                let intervalID = setInterval(() => {
                    this.websocket = this.connect();
                    if (this.websocket) {
                        clearInterval(intervalID);
                    }
                }, 10000);
            }
            
            else if (event.type === "message") {
                let data = JSON.parse(event.data);
                if (data.type === "internal") {
                    this.infoDiv.innerText = `User: ${data.username}`;
                }

                else if (data.type === "error" && data.reason === "unauthorized") {
                    this.infoDiv.innerText = `Авторизуйтесь!`;
                    this.disconnect();
                }
                //this.addNewMessageInChat(event.data);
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

    async login() {
        let formData = new FormData();
        formData.append("username", this.usernameInput.value);
        formData.append("password", this.passwordInput.value);
        let response = await fetch(
            "http://localhost:8000/login",
            {
                method: "POST",
                credentials: "include",
                body: formData
            }
        )
        let data = await response.json();
        if (data.type === "internal") {
            this.infoDiv.innerText = `User: ${data.username}`;
            this.usernameInput.value = "";
            this.passwordInput.value = "";
            return true;
        }
        else if (response.status === 401) {
            this.infoDiv.innerText = `User: ${data.detail}`;
            return false;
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

let chat = new Chat("ws://localhost:8000/chat");