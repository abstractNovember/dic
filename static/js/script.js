var messages = document.getElementById('messages');
var messageText = document.getElementById('messageText');
var inputPreview = document.getElementById('input-preview');
var historyList = document.getElementById('history-list');
var tokenUsageStats = document.getElementById('token-usage-stats');
var pastedImage = null;

messageText.addEventListener('paste', function(event) {
    var items = (event.clipboardData || event.originalEvent.clipboardData).items;
    for (var index in items) {
        var item = items[index];
        if (item.kind === 'file') {
            var blob = item.getAsFile();
            pastedImage = new File([blob], "pasted_image.png",{type:"image/png", lastModified:new Date().getTime()});
            var reader = new FileReader();
            reader.onload = function(event) {
                inputPreview.innerHTML = '<img src="' + event.target.result + '" style="max-width: 100px; max-height: 100px; margin: 5px; border-radius: 5px;">' +
                                         '<button onclick="removeImage()" style="position: absolute; top: 0; right: 0; background: rgba(0,0,0,0.5); color: white; border: none; border-radius: 50%; cursor: pointer;">X</button>';
                inputPreview.style.position = 'relative';
            };
            reader.readAsDataURL(blob);
            messageText.value = ''; // Clear textarea
        }
    }
});

function removeImage() {
    pastedImage = null;
    inputPreview.innerHTML = '';
}

function sendMessage() {
    var message = messageText.value;
    var formData = new FormData();

    const sendRequest = () => {
        var botMessageDiv = document.createElement('div');
        botMessageDiv.className = 'message bot-message';
        // We'll add a paragraph tag that we can stream content into
        botMessageDiv.innerHTML = '<p></p>';
        messages.appendChild(botMessageDiv);
        messages.scrollTop = messages.scrollHeight;

        fetch('/translate', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            let p_element = botMessageDiv.querySelector('p');
            p_element.innerHTML = `<span class="response-part">${data.eng_text}</span><span class="response-part"><b>${data.ukr_text}</b></span><span class="response-part"><i>${data.comment}</i></span>`;
            
            var tokenUsageP = document.createElement('p');
            tokenUsageP.className = 'token-usage';
            tokenUsageP.innerHTML = `Input tokens: ${data.input_tokens} | Output tokens: ${data.output_tokens}`;
            botMessageDiv.appendChild(tokenUsageP);

            const inputCost = (data.input_tokens / 1000000) * 0.25;
            const outputCost = (data.output_tokens / 1000000) * 2.00;
            const totalCostUSD = inputCost + outputCost;
            const totalCostUAH = totalCostUSD * 41;

            var costP = document.createElement('p');
            costP.className = 'token-usage';
            costP.innerHTML = `Cost: ${totalCostUAH.toFixed(2)} UAH`;
            botMessageDiv.appendChild(costP);
            
            messages.scrollTop = messages.scrollHeight;

            loadHistory();
            loadTokenUsage();
        })
        .catch(error => {
            console.error('Error:', error);
            let p_element = botMessageDiv.querySelector('p');
            if(p_element) {
                p_element.innerText = 'An error occurred while fetching the translation.';
            }
        });
    }

    if (pastedImage) {
        formData.append('image', pastedImage);
        var reader = new FileReader();
        reader.onload = function(event) {
            messages.innerHTML = ''; // Clear previous messages
            var userMessageDiv = document.createElement('div');
            userMessageDiv.className = 'message user-message';
            userMessageDiv.innerHTML = '<img src="' + event.target.result + '" style="max-width: 100%; border-radius: 10px;">';
            messages.appendChild(userMessageDiv);
            sendRequest(); // Call sendRequest after the image is loaded and displayed
        }
        reader.readAsDataURL(pastedImage);

    } else if (message.trim() !== '') {
        messages.innerHTML = ''; // Clear previous messages
        formData.append('prompt', message);
        var userMessageDiv = document.createElement('div');
        userMessageDiv.className = 'message user-message';
        userMessageDiv.innerHTML = '<p>' + message + '</p>';
        messages.appendChild(userMessageDiv);
        sendRequest(); // Call sendRequest for text messages
    } else {
        return;
    }

    messageText.value = '';
    removeImage();
}

function loadHistory() {
    fetch('/translations')
        .then(response => response.json())
        .then(data => {
            historyList.innerHTML = '';
            data.forEach(item => {
                var div = document.createElement('div');
                div.className = 'history-item';
                div.innerHTML = `<p class="eng-text">${item.eng_text}</p><p class="ukr-text">${item.ukr_text}</p>`;
                historyList.appendChild(div);
            });
        });
}

function loadTokenUsage() {
    fetch('/token-usage/today')
        .then(response => response.json())
        .then(data => {
            const inputCost = (data.input_tokens / 1000000) * 0.25;
            const outputCost = (data.output_tokens / 1000000) * 2.00;
            const totalCostUSD = inputCost + outputCost;
            const totalCostUAH = totalCostUSD * 41;

            tokenUsageStats.innerHTML = `<p>Input: ${data.input_tokens}</p><p>Output: ${data.output_tokens}</p><p>Cost: ${totalCostUAH.toFixed(2)} UAH</p>`;
        });
}

messageText.addEventListener('keypress', function(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

window.onload = function() {
    loadHistory();
    loadTokenUsage();

    var toggleHistoryBtn = document.getElementById('toggle-history-btn');
    var showHistoryBtn = document.getElementById('show-history-btn');
    var historyContainer = document.getElementById('history-container');
    var chatContainer = document.getElementById('chat-container');
    var tokenUsageContainer = document.getElementById('token-usage-container');

    toggleHistoryBtn.addEventListener('click', function() {
        historyContainer.classList.add('hidden');
        showHistoryBtn.style.display = 'block';
        chatContainer.style.width = '60%';
        tokenUsageContainer.style.width = '40%';
    });

    showHistoryBtn.addEventListener('click', function() {
        historyContainer.classList.remove('hidden');
        showHistoryBtn.style.display = 'none';
        chatContainer.style.width = '60%';
        tokenUsageContainer.style.width = '20%';
    });
};