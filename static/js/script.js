
            var messages = document.getElementById('messages');
            var messageText = document.getElementById('messageText');
            var inputPreview = document.getElementById('input-preview');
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
                    botMessageDiv.innerHTML = '<div class="loader"><span class="dot1"></span><span class="dot2"></span><span class="dot3"></span></div>';
                    messages.appendChild(botMessageDiv);
                    messages.scrollTop = messages.scrollHeight;

                    fetch('/translate', {
                        method: 'POST',
                        body: formData
                    })
                    .then(response => response.json())
                    .then(data => {
                        botMessageDiv.innerHTML = '<p>' + data.replace(/\n/g, '<br>') + '</p>';
                        messages.scrollTop = messages.scrollHeight;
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

            messageText.addEventListener('keypress', function(event) {
                if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage();
                }
            });
        