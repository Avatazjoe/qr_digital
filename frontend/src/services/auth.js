import axios from 'axios'

const API_URL = '/api/v1/auth/'

class AuthService {
  async login(username, password) {
    const response = await axios.post(API_URL + 'login/', {
      username,
      password
    })
    if (response.data.access) {
      localStorage.setItem('user', JSON.stringify(response.data))
    }
    return response.data
  }

  logout() {
    localStorage.removeItem('user')
  }

  async register(username, email, password, business_name) {
    return axios.post(API_URL + 'register/', {
      username,
      email,
      password,
      business_name
    })
  }

  getCurrentUser() {
    return JSON.parse(localStorage.getItem('user'))
  }

  getAccessToken() {
    const user = this.getCurrentUser()
    return user ? user.access : null
  }
}

export default new AuthService()
