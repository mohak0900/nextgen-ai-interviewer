import axios from "axios";

export const api = axios.create({
  baseURL: "/api/v1",
});

export const createSession = (payload) =>
  api.post("/interview/sessions", payload);

export const getSession = (sessionId) =>
  api.get(`/interview/sessions/${sessionId}`);

export const uploadResume = (sessionId, file) => {
  const form = new FormData();
  form.append("file", file);
  return api.post(`/resume/${sessionId}/upload`, form);
};

export const uploadJobDescription = (sessionId, { file, text }) => {
  const form = new FormData();

  if (file) form.append("file", file);
  if (text) form.append("text", text);

  return api.post(`/job-description/${sessionId}/upload`, form);
};

export const getNextQuestion = (sessionId) =>
  api.post(`/interview/sessions/${sessionId}/next-question`);

export const submitAnswer = (questionId, audioBlob) => {
  const form = new FormData();
  form.append("audio", audioBlob, "answer.webm");

  return api.post(`/interview/questions/${questionId}/answer`, form);
};

export const generateReport = (sessionId) =>
  api.post(`/report/${sessionId}/generate`);

export const getReport = (sessionId) =>
  api.get(`/report/${sessionId}`);

/* NEW */

export const endInterview = (sessionId) =>
  api.post(`/interview/sessions/${sessionId}/end`);