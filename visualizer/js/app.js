/* eslint-disable no-var */
window.NT036 = window.NT036 || {};

(function () {
  "use strict";

  var DATA = window.NT036.DATA;
  var CHAPTERS = window.NT036.CHAPTERS;

  var activeChapter = 1;
  var storyPlaying = false;
  var storyIndex = 0;
  var storyTimer = null;
  var storyRaf = null;
  var storyStepStart = 0;

  function showChapter(ch, updateHash) {
    var num = Math.max(1, Math.min(5, Math.trunc(ch)));
    activeChapter = num;

    document.querySelectorAll(".chapter-tab").forEach(function (tab) {
      var isSel = Number(tab.dataset.chapter) === num;
      tab.setAttribute("aria-selected", String(isSel));
    });
    document.querySelectorAll(".chapter-panel").forEach(function (panel) {
      panel.hidden = Number(panel.dataset.chapter) !== num;
    });

    if (updateHash !== false) {
      try {
        history.replaceState(null, "", "#" + num);
      } catch (_err) {
        // Ignore history restriction on some file:// contexts
      }
    }

    // Draw canvases synchronously right after unhiding the panel so there is zero blank frame
    CHAPTERS.onChapterVisible(num);
    requestAnimationFrame(function () {
      CHAPTERS.onChapterVisible(num);
    });
  }

  function clearStoryTimers() {
    if (storyTimer) {
      clearTimeout(storyTimer);
      storyTimer = null;
    }
    if (storyRaf) {
      cancelAnimationFrame(storyRaf);
      storyRaf = null;
    }
  }

  function updateStoryUI() {
    var toggle = document.getElementById("story-toggle");
    var label = document.getElementById("story-toggle-label");
    var iconPlay = toggle.querySelector(".icon-play");
    var iconPause = toggle.querySelector(".icon-pause");
    var banner = document.getElementById("story-banner");

    toggle.setAttribute("aria-pressed", String(storyPlaying));
    label.textContent = storyPlaying ? "Pause" : "Mode histoire";
    iconPlay.hidden = storyPlaying;
    iconPause.hidden = !storyPlaying;
    banner.hidden = !storyPlaying;
  }

  function applyStoryStep(idx) {
    var steps = DATA.STORY_STEPS;
    storyIndex = ((idx % steps.length) + steps.length) % steps.length;
    var step = steps[storyIndex];

    showChapter(step.chapter, false);
    document.getElementById("story-caption").textContent = step.text;
    document.getElementById("story-counter").textContent =
      storyIndex + 1 + " / " + steps.length;

    var act = step.action || {};
    if (act.preset) CHAPTERS.setCh1Preset(act.preset);
    if (act.pairIndex !== undefined || act.circleCenter !== undefined) {
      CHAPTERS.setCh2State(act);
    }
    if (act.inspectCell) CHAPTERS.setCh3Inspect(act.inspectCell);
    if (act.triggerCascade) {
      requestAnimationFrame(function () {
        CHAPTERS.startCh4Cascade();
      });
    } else {
      CHAPTERS.stopCascade();
    }
    if (act.triplePreset !== undefined) {
      CHAPTERS.setCh4TriplePreset(act.triplePreset);
    }
    if (act.matrixFocus) {
      CHAPTERS.setCh5Focus(act.matrixFocus[0], act.matrixFocus[1]);
    }

    clearStoryTimers();
    if (!storyPlaying) return;

    var fill = document.getElementById("story-progress-fill");
    storyStepStart = performance.now();
    var reduced =
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (!reduced) {
      var tick = function (now) {
        if (!storyPlaying) return;
        var p = Math.min(1, (now - storyStepStart) / step.durationMs);
        fill.style.transform = "scaleX(" + p + ")";
        if (p < 1) storyRaf = requestAnimationFrame(tick);
      };
      fill.style.transform = "scaleX(0)";
      storyRaf = requestAnimationFrame(tick);
    } else {
      fill.style.transform = "scaleX(1)";
    }

    storyTimer = setTimeout(function () {
      if (storyIndex + 1 < steps.length) {
        applyStoryStep(storyIndex + 1);
      } else {
        stopStory();
      }
    }, step.durationMs);
  }

  function startStory(fromBeginning) {
    storyPlaying = true;
    updateStoryUI();
    applyStoryStep(fromBeginning ? 0 : storyIndex);
  }

  function stopStory() {
    storyPlaying = false;
    clearStoryTimers();
    CHAPTERS.stopCascade();
    updateStoryUI();
  }

  function init() {
    CHAPTERS.initAll();

    document.querySelectorAll(".chapter-tab").forEach(function (tab) {
      tab.addEventListener("click", function () {
        if (storyPlaying) stopStory();
        showChapter(Number(tab.dataset.chapter), true);
      });
    });

    document
      .getElementById("story-toggle")
      .addEventListener("click", function () {
        if (storyPlaying) stopStory();
        else startStory(true);
      });

    document.getElementById("story-prev").addEventListener("click", function () {
      if (storyPlaying) applyStoryStep(storyIndex - 1);
    });
    document.getElementById("story-next").addEventListener("click", function () {
      if (storyPlaying) applyStoryStep(storyIndex + 1);
    });
    document.getElementById("story-stop").addEventListener("click", stopStory);

    // Pause story if user manually clicks inside the interactive stage
    document.getElementById("main-stage").addEventListener("pointerdown", function () {
      if (storyPlaying) stopStory();
    });

    // Global keyboard shortcuts (safely ignoring inputs & buttons for Space)
    window.addEventListener("keydown", function (ev) {
      var tag = ev.target && ev.target.tagName ? ev.target.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (ev.metaKey || ev.ctrlKey || ev.altKey) return;

      if (ev.key >= "1" && ev.key <= "5") {
        if (storyPlaying) stopStory();
        showChapter(Number(ev.key), true);
      } else if (ev.key === "ArrowRight" && !ev.target.closest("#ch5-matrix")) {
        if (storyPlaying) applyStoryStep(storyIndex + 1);
        else showChapter(activeChapter + 1, true);
      } else if (ev.key === "ArrowLeft" && !ev.target.closest("#ch5-matrix")) {
        if (storyPlaying) applyStoryStep(storyIndex - 1);
        else showChapter(activeChapter - 1, true);
      } else if (ev.key === " " && tag !== "button") {
        ev.preventDefault();
        if (storyPlaying) stopStory();
        else startStory(false);
      }
    });

    // Resize redraw for HiDPI canvases
    var resizeDebounce = null;
    window.addEventListener("resize", function () {
      clearTimeout(resizeDebounce);
      resizeDebounce = setTimeout(function () {
        CHAPTERS.onChapterVisible(activeChapter);
      }, 120);
    });

    // Restore hash chapter if present
    var h = (window.location.hash || "").replace("#", "");
    var initialCh = /^[1-5]$/.test(h) ? Number(h) : 1;
    showChapter(initialCh, false);
    requestAnimationFrame(function () {
      document.body.classList.add("is-ready");
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
