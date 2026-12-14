
document.addEventListener("DOMContentLoaded", function () {

    const video = document.getElementById("cameraPreview");
    const canvas = document.getElementById("captureCanvas");

    const startCamera = document.getElementById("startCamera");
    const scanLeaf = document.getElementById("scanLeaf");
    const stopCamera = document.getElementById("stopCamera");

    const imageInput = document.getElementById("imageInput");
    const imagePreview = document.getElementById("imagePreview");

    const analyzeImage = document.getElementById("analyzeImage");
    const cameraMessage = document.getElementById("cameraMessage");
    const message = document.getElementById("message");

    const resultBox = document.getElementById("resultBox");
    const diseaseResult = document.getElementById("diseaseResult");

    let cameraStream = null;
    let selectedImage = null;
    let previewURL = null;

    // Show selected image
    function showImage(blob) {

        selectedImage = blob;

        if (previewURL) {
            URL.revokeObjectURL(previewURL);
        }

        previewURL = URL.createObjectURL(blob);

        imagePreview.src = previewURL;
        imagePreview.style.display = "block";

        analyzeImage.disabled = false;
        resultBox.style.display = "none";

        message.textContent = "Image ready for AI analysis!";
        message.style.color = "green";
    }

    // Stop camera
    function stopCameraStream() {

        if (cameraStream) {
            cameraStream.getTracks().forEach(track => track.stop());
            cameraStream = null;
        }

        video.srcObject = null;
        video.style.display = "none";

        startCamera.disabled = false;
        scanLeaf.disabled = true;
        stopCamera.disabled = true;
    }

    // Open camera
    startCamera.addEventListener("click", async function () {

        try {

            cameraStream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: "environment" },
                audio: false
            });

            video.srcObject = cameraStream;
            video.style.display = "block";

            await video.play();

            startCamera.disabled = true;
            scanLeaf.disabled = false;
            stopCamera.disabled = false;

            cameraMessage.textContent =
                "Camera started! Keep the leaf in front.";

        } catch (error) {

            cameraMessage.textContent =
                "Camera access failed. Please allow camera permission.";

            console.error("Camera Error:", error);
        }
    });

    // Capture leaf image
    scanLeaf.addEventListener("click", function () {

        if (!cameraStream || !video.videoWidth) {
            cameraMessage.textContent = "Please open camera first.";
            return;
        }

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const context = canvas.getContext("2d");

        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        canvas.toBlob(function (blob) {

            if (!blob) {
                cameraMessage.textContent = "Image capture failed.";
                return;
            }

            const capturedFile = new File(
                [blob],
                "crop-leaf.jpg",
                { type: "image/jpeg" }
            );

            imageInput.value = "";
            showImage(capturedFile);

            cameraMessage.textContent = "Leaf captured successfully!";

        }, "image/jpeg", 0.90);
    });

    // Stop camera button
    stopCamera.addEventListener("click", function () {

        stopCameraStream();
        cameraMessage.textContent = "Camera stopped.";

    });

    // Upload image
    imageInput.addEventListener("change", function () {

        const file = this.files[0];

        if (!file) return;

        if (!["image/jpeg", "image/png"].includes(file.type)) {

            message.textContent = "Please select JPG or PNG image.";
            message.style.color = "red";

            this.value = "";
            return;
        }

        if (file.size > 5 * 1024 * 1024) {

            message.textContent = "Image must be less than 5 MB.";
            message.style.color = "red";

            this.value = "";
            return;
        }

        stopCameraStream();
        showImage(file);

        cameraMessage.textContent = "Image selected successfully.";

    });

    // AI prediction
    analyzeImage.addEventListener("click", async function () {

        if (!selectedImage) {
            message.textContent = "Please select a crop image first.";
            message.style.color = "red";
            return;
        }

        const formData = new FormData();
        formData.append("image", selectedImage, "crop-leaf.jpg");

        analyzeImage.disabled = true;

        message.textContent = "AI is analyzing your crop image...";
        message.style.color = "blue";

        resultBox.style.display = "none";

        try {

            const response = await fetch("/predict", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || "Prediction failed.");
            }

            diseaseResult.textContent = "";

            const disease = document.createElement("p");
            disease.textContent = "Disease: " + data.disease;

            const confidence = document.createElement("p");
            confidence.textContent = "Confidence: " + data.confidence + "%";

            const treatmentButton = document.createElement("a");
            treatmentButton.textContent = "Get Treatment";
            treatmentButton.className = "btn btn-success mt-2";
            treatmentButton.href =
                "/treatment?disease=" + encodeURIComponent(data.raw_label);

            diseaseResult.appendChild(disease);
            diseaseResult.appendChild(confidence);
            diseaseResult.appendChild(treatmentButton);

            resultBox.style.display = "block";

            message.textContent = "AI analysis completed successfully!";
            message.style.color = "green";

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";

            console.error("AI Prediction Error:", error);

        } finally {

            analyzeImage.disabled = false;

        }
    });

    // Stop camera when leaving page
    window.addEventListener("beforeunload", stopCameraStream);

});
