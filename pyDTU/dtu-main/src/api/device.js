import request from '@/utils/request'

// 获取设备列表
export function getDeviceList(params) {
  return request({
    url: '/api/device/list',
    method: 'get',
    params
  })
}

// 获取设备详情
export function getDeviceDetail(id) {
  return request({
    url: `/api/device/${id}`,
    method: 'get'
  })
}

// 创建设备
export function createDevice(data) {
  return request({
    url: '/api/device',
    method: 'post',
    data
  })
}

// 更新设备
export function updateDevice(id, data) {
  console.log('updateDevice API - id:', id);
  console.log('updateDevice API - data:', data);
  return request({
    url: `/api/device/${id}`,
    method: 'put',
    data: data
  })
}

// 删除设备
export function deleteDevice(id) {
  return request({
    url: `/api/device/${id}`,
    method: 'delete'
  })
}

// 更新设备连接状态
export function updateDeviceConnection(deviceCode, data) {
  return request({
    url: `/api/device/connection/${deviceCode}`,
    method: 'put',
    data
  })
}

// 获取设备数据
export function getDeviceData(params) {
  return request({
    url: '/api/device/data/list',
    method: 'get',
    params
  })
}

// 采集设备数据
export function collectDeviceData(data) {
  return request({
    url: '/api/device/data/collect',
    method: 'post',
    data
  })
}

// 批量采集设备数据
export function collectBatchDeviceData() {
  return request({
    url: '/api/device/data/collect/batch',
    method: 'post'
  })
}