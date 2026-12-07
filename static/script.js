const resumeFileInput = document.getElementById("resume-file");
const jobFileInput = document.getElementById("job-file");
const resumeText = document.getElementById("resume-text");
const jobText = document.getElementById("job-text");
const resumeFileStatus = document.getElementById("resume-file-status");
const jobFileStatus = document.getElementById("job-file-status");
const resumeClearBtn = document.getElementById("resume-clear-btn");
const jobClearBtn = document.getElementById("job-clear-btn");
const inputError = document.getElementById("input-error");

const analyzeBtn = document.getElementById("analyze-btn");
const analyzeLoading = document.getElementById("analyze-loading");
const analyzeError = document.getElementById("analyze-error");
const analysisResults = document.getElementById("analysis-results");

const matchScoreValue = document.getElementById("match-score-value");
const matchScoreTrack = document.getElementById("match-score-track");
const matchScoreBar = document.getElementById("match-score-bar");
const overallAssessment = document.getElementById("overall-assessment");
const matchingSkills = document.getElementById("matching-skills");
const missingQualifications = document.getElementById("missing-qualifications");
const relevantExperience = document.getElementById("relevant-experience");
const recommendations = document.getElementById("recommendations");
const suggestedKeywords = document.getElementById("suggested-keywords");
const analysisJson = document.getElementById("analysis-json");

const sectionSelect = document.getElementById("section-select");
const improveBtn = document.getElementById("improve-btn");
const improveLoading = document.getElementById("improve-loading");
const improveError = document.getElementById("improve-error");
const improvementResults = document.getElementById("improvement-results");

const originalSection = document.getElementById("original-section");
const improvedSection = document.getElementById("improved-section");
const improvementExplanation = document.getElementById("improvement-explanation");
const improvementKeywords = document.getElementById("improvement-keywords");

function showError(element, message) {
    element.textContent = message;
    element.hidden = false;
}

function clearError(element) {
    element.textContent = "";
    element.hidden = true;
}

function renderList(listElement, items) {
    listElement.innerHTML = "";

    if (!items || (Array.isArray(items) && items.length === 0)) {
        const li = document.createElement("li");
        li.className = "result-empty";
        li.textContent = "None identified.";
        listElement.appendChild(li);
        return;
    }

    if (Array.isArray(items)) {
        for (const item of items) {
            const li = document.createElement("li");
            li.textContent = String(item);
            listElement.appendChild(li);
        }
        return;
    }

    const li = document.createElement("li");
    li.className = "result-empty";
    li.textContent = String(items);
    listElement.appendChild(li);
}

async function handleFileChange(fileInput, textarea, statusElement, clearButton) {
    clearError(inputError);
    const file = fileInput.files[0];

    if (!file) {
        statusElement.textContent = "";
        clearButton.hidden = true;
        return;
    }

    statusElement.textContent = "Reading " + file.name + "...";
    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch("/extract", {
            method: "POST",
            body: formData
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to read document.");
        }

        textarea.value = data.text;
        statusElement.textContent = "Loaded: " + data.filename;
        clearButton.hidden = false;
    } catch (error) {
        fileInput.value = "";
        statusElement.textContent = "";
        clearButton.hidden = true;
        showError(inputError, error.message || "Unable to read document.");
    }
}

function clearUploadedFile(fileInput, textarea, statusElement, clearButton) {
    fileInput.value = "";
    textarea.value = "";
    statusElement.textContent = "";
    clearButton.hidden = true;
    clearError(inputError);
}

resumeFileInput.addEventListener("change", () => {
    handleFileChange(resumeFileInput, resumeText, resumeFileStatus, resumeClearBtn);
});

jobFileInput.addEventListener("change", () => {
    handleFileChange(jobFileInput, jobText, jobFileStatus, jobClearBtn);
});

resumeClearBtn.addEventListener("click", () => {
    clearUploadedFile(resumeFileInput, resumeText, resumeFileStatus, resumeClearBtn);
});

jobClearBtn.addEventListener("click", () => {
    clearUploadedFile(jobFileInput, jobText, jobFileStatus, jobClearBtn);
});

analyzeBtn.addEventListener("click", async () => {
    clearError(analyzeError);
    clearError(inputError);

    const resume = resumeText.value;
    const jobDescription = jobText.value;

    if (!resume.trim() || !jobDescription.trim()) {
        showError(analyzeError, "Please enter a resume and job description.");
        return;
    }

    analyzeBtn.disabled = true;
    analyzeLoading.hidden = false;

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                resume: resume,
                job_description: jobDescription
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed.");
        }

        const score = Math.max(0, Math.min(100, Number(data.match_score) || 0));
        matchScoreValue.textContent = score + " / 100";
        matchScoreBar.style.width = score + "%";
        matchScoreTrack.setAttribute("aria-valuenow", String(score));

        overallAssessment.textContent = data.overall_assessment || "";
        renderList(matchingSkills, data.matching_skills);
        renderList(missingQualifications, data.missing_qualifications);
        renderList(relevantExperience, data.relevant_experience);
        renderList(recommendations, data.recommendations);
        renderList(suggestedKeywords, data.suggested_keywords);
        analysisJson.textContent = JSON.stringify(data, null, 2);

        analysisResults.hidden = false;
    } catch (error) {
        showError(analyzeError, error.message || "Analysis failed.");
    } finally {
        analyzeBtn.disabled = false;
        analyzeLoading.hidden = true;
    }
});

improveBtn.addEventListener("click", async () => {
    clearError(improveError);
    clearError(inputError);

    const resume = resumeText.value;
    const jobDescription = jobText.value;
    const section = sectionSelect.value;

    if (!resume.trim() || !jobDescription.trim()) {
        showError(improveError, "Please enter a resume and job description.");
        return;
    }

    improveBtn.disabled = true;
    improveLoading.hidden = false;

    try {
        const response = await fetch("/improve", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                resume: resume,
                job_description: jobDescription,
                section: section
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Improvement failed.");
        }

        originalSection.textContent = data.original_section || "";
        improvedSection.textContent = data.improved_section || "";
        improvementExplanation.textContent = data.explanation || "";
        renderList(improvementKeywords, data.suggested_keywords);

        improvementResults.hidden = false;
    } catch (error) {
        showError(improveError, error.message || "Improvement failed.");
    } finally {
        improveBtn.disabled = false;
        improveLoading.hidden = true;
    }
});
