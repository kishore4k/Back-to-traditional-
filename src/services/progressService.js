// Simple local progress tracking using localStorage
// No authentication for Day 1

const STORAGE_KEY = 'backToTraditional_progress';

function getProgress() {
  try { const stored = localStorage.getItem(STORAGE_KEY); return stored ? JSON.parse(stored) || {} : {}; } catch { return {}; }
}

function saveProgress(progress) {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(progress)); } catch { /* storage unavailable */ }
}

export function markLessonComplete(craftId, lessonId) {
  const progress = getProgress();
  
  if (!progress[craftId]) {
    progress[craftId] = { completedLessons: [] };
  }
  
  if (!progress[craftId].completedLessons.includes(lessonId)) {
    progress[craftId].completedLessons.push(lessonId);
  }
  
  saveProgress(progress);
}

export function isLessonComplete(craftId, lessonId) {
  const progress = getProgress();
  return progress[craftId]?.completedLessons?.includes(lessonId) || false;
}

export function getCraftProgress(craftId) {
  const progress = getProgress();
  return progress[craftId]?.completedLessons || [];
}

export function getProgressPercentage(craftId, totalLessons) {
  const completed = getCraftProgress(craftId).length;
  return totalLessons > 0 ? Math.min(100, Math.round((completed / totalLessons) * 100)) : 0;
}

export function clearProgress(craftId) {
  const progress = getProgress();
  delete progress[craftId];
  saveProgress(progress);
}
