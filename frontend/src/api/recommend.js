import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

export function recommend(file) {
  const formData = new FormData()
  formData.append('resume', file)
  return api.post('/recommend', formData)
}
