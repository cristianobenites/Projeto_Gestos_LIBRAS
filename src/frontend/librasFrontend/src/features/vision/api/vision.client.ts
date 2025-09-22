import axios from 'axios'
import { ENV } from '@/shared/config/env'
import { ENDPOINTS } from '@/shared/config/endpoints'

export const visionApi = axios.create({
  baseURL: ENV.VISION_BASE_URL,
  timeout: 15000,
})

export type StartParams = {
  camera_index?: number
  target_fps?: number
  width?: number | null
  height?: number | null
}

export async function startDetect(params: StartParams = {}) {
  const { camera_index = 0, target_fps = 30, width = null, height = null } = params
  const { data } = await visionApi.post(ENDPOINTS.vision.start, null, {
    params: { camera_index, target_fps, width, height },
  })
  return data
}

export async function stopDetect() {
  const { data } = await visionApi.post(ENDPOINTS.vision.stop)
  return data
}

export type PredictionResponse =
  | { status: 'ok'; prediction: { label: string; confidence: number }; message: string }
  | { status: 'no_prediction_yet' }

export async function getPrediction() {
  const { data } = await visionApi.get<PredictionResponse>(ENDPOINTS.vision.prediction)
  return data
}

export const streamUrl = () =>
  `${ENV.VISION_BASE_URL}${ENDPOINTS.vision.stream}?quality=85&_=${Date.now()}`
