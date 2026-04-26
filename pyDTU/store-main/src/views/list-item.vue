<template>
  <div class="project-overview">
    <!-- 页面标题和操作栏 -->
    <div class="page-header">
      <div class="header-left">
        <el-button type="text" @click="goBack" class="back-button">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h1 class="page-title">{{ repositoryName }}</h1>
      </div>
      <div class="header-right">
        <el-input
          v-model="searchQuery"
          placeholder="搜索项目..."
          size="default"
          class="search-input"
          clearable
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" size="default" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>
          添加项目
        </el-button>
      </div>
    </div>

    <!-- 项目列表 -->
    <div class="project-list" v-loading="loading">
      <div v-if="filteredProjects.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无项目">
          <el-button type="primary" @click="showCreateDialog">创建第一个项目</el-button>
        </el-empty>
      </div>
      
      <div v-else class="project-grid">
        <el-card 
          v-for="project in filteredProjects" 
          :key="project.id" 
          class="project-card"
          shadow="hover"
        >
          <div class="card-header">
            <div class="project-info">
              <div class="project-name-row">
                <h3 class="project-name">{{ project.name }}</h3>
                <el-tag 
                  :type="getStatusType(project.status)" 
                  size="small"
                  class="status-tag"
                >
                  {{ project.status }}
                </el-tag>
              </div>
              <p class="project-description">{{ project.description || '暂无描述' }}</p>
              <div class="project-tech" v-if="project.technologies && project.technologies.length">
                <el-tag 
                  v-for="tech in project.technologies" 
                  :key="tech" 
                  size="small" 
                  type="info"
                  class="tech-tag"
                >
                  {{ tech }}
                </el-tag>
              </div>
            </div>
          </div>
          
          <div class="card-footer">
            <div class="project-meta">
              <span class="update-time">
                <el-icon><Clock /></el-icon>
                {{ formatTime(project.updatedAt) }}
              </span>
              <span class="project-version" v-if="project.version">
                <el-icon><Document /></el-icon>
                v{{ project.version }}
              </span>
            </div>
            
            <div class="project-actions">
              <el-tooltip content="查看项目" placement="top">
                <el-button 
                  type="primary" 
                  size="small" 
                  circle 
                  @click="viewProject(project)"
                >
                  <el-icon><View /></el-icon>
                </el-button>
              </el-tooltip>
              
              <el-tooltip content="编辑项目" placement="top">
                <el-button 
                  type="info" 
                  size="small" 
                  circle 
                  @click="editProject(project)"
                >
                  <el-icon><Edit /></el-icon>
                </el-button>
              </el-tooltip>
              
              <el-tooltip content="删除项目" placement="top">
                <el-button 
                  type="danger" 
                  size="small" 
                  circle 
                  @click="confirmDelete(project)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </el-tooltip>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 新建项目对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="添加项目"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form 
        ref="createFormRef" 
        :model="createForm" 
        :rules="createRules" 
        label-width="80px"
      >
        <el-form-item label="项目名称" prop="name">
          <el-input 
            v-model="createForm.name" 
            placeholder="请输入项目名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="createForm.description" 
            type="textarea" 
            placeholder="请输入项目描述（可选）"
            :rows="3"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="技术栈" prop="technologies">
          <el-select
            v-model="createForm.technologies"
            multiple
            filterable
            allow-create
            placeholder="请选择或输入技术栈"
            style="width: 100%"
          >
            <el-option
              v-for="tech in techOptions"
              :key="tech"
              :label="tech"
              :value="tech"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="版本号" prop="version">
          <el-input 
            v-model="createForm.version" 
            placeholder="例如: 1.0.0"
            maxlength="20"
          />
        </el-form-item>
        
        <el-form-item label="状态" prop="status">
          <el-select v-model="createForm.status" placeholder="请选择项目状态" style="width: 100%">
            <el-option label="开发中" value="开发中" />
            <el-option label="测试中" value="测试中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已暂停" value="已暂停" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="createDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="createLoading" @click="handleCreate">
            添加项目
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 编辑项目对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑项目"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form 
        ref="editFormRef" 
        :model="editForm" 
        :rules="createRules" 
        label-width="80px"
      >
        <el-form-item label="项目名称" prop="name">
          <el-input 
            v-model="editForm.name" 
            placeholder="请输入项目名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="editForm.description" 
            type="textarea" 
            placeholder="请输入项目描述（可选）"
            :rows="3"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="技术栈" prop="technologies">
          <el-select
            v-model="editForm.technologies"
            multiple
            filterable
            allow-create
            placeholder="请选择或输入技术栈"
            style="width: 100%"
          >
            <el-option
              v-for="tech in techOptions"
              :key="tech"
              :label="tech"
              :value="tech"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="版本号" prop="version">
          <el-input 
            v-model="editForm.version" 
            placeholder="例如: 1.0.0"
            maxlength="20"
          />
        </el-form-item>
        
        <el-form-item label="状态" prop="status">
          <el-select v-model="editForm.status" placeholder="请选择项目状态" style="width: 100%">
            <el-option label="开发中" value="开发中" />
            <el-option label="测试中" value="测试中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已暂停" value="已暂停" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="editLoading" @click="handleEdit">
            保存更改
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 文件列表对话框 -->
    <el-dialog
      v-model="fileListVisible"
      :title="`${currentViewProject?.name} - 文件列表`"
      width="600px"
      :close-on-click-modal="false"
    >
      <div class="file-list">
        <el-table :data="currentViewProject?.files || []" style="width: 100%">
          <el-table-column prop="name" label="文件名" min-width="200">
            <template #default="{ row }">
              <div class="file-name">
                <el-icon class="file-icon">
                  <Document v-if="row.type === 'md'" />
                  <Folder v-else />
                </el-icon>
                <span>{{ row.name }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="type" label="类型" width="80">
            <template #default="{ row }">
              <el-tag :type="row.type === 'zip' ? 'warning' : 'success'" size="small">
                {{ row.type.toUpperCase() }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="size" label="大小" width="100">
            <template #default="{ row }">
              {{ formatSize(row.size) }}
            </template>
          </el-table-column>
          <el-table-column prop="updatedAt" label="更新时间" width="120">
            <template #default="{ row }">
              {{ formatTime(row.updatedAt) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button
                v-if="row.type === 'md'"
                type="primary"
                size="small"
                @click="viewFile(row)"
              >
                查看
              </el-button>
              <el-button
                v-if="row.type === 'zip'"
                type="success"
                size="small"
                @click="downloadFile(row)"
              >
                下载
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>

    <!-- 文件内容查看器 -->
    <el-dialog
      v-model="fileViewerVisible"
      :title="currentFile?.name"
      width="80%"
      :close-on-click-modal="false"
      class="file-viewer-dialog"
    >
      <div class="file-content">
        <div v-if="currentFile?.type === 'md'" class="markdown-content">
          <div v-html="renderedMarkdown" class="markdown-body"></div>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="fileViewerVisible = false">关闭</el-button>
          <el-button type="primary" @click="downloadFile(currentFile)">
            <el-icon><Download /></el-icon>
            下载文件
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup name="ListItem">
import { ref, reactive, computed, onMounted, getCurrentInstance } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  Plus,
  Clock,
  Document,
  View,
  Edit,
  Delete,
  ArrowLeft,
  Folder,
  Download
} from '@element-plus/icons-vue'

const { proxy } = getCurrentInstance()
const route = useRoute()
const router = useRouter()

// 响应式数据
const loading = ref(false)
const searchQuery = ref('')
const createDialogVisible = ref(false)
const editDialogVisible = ref(false)
const createLoading = ref(false)
const editLoading = ref(false)
const currentEditProject = ref(null)
const currentViewProject = ref(null)
const repositoryName = ref('')
const fileListVisible = ref(false)
const fileViewerVisible = ref(false)
const currentFile = ref(null)
const fileContent = ref('')

// 技术栈选项
const techOptions = [
  'Vue.js', 'React', 'Angular', 'Node.js', 'Express', 'Koa',
  'Python', 'Django', 'Flask', 'Java', 'Spring Boot', 'MySQL',
  'PostgreSQL', 'MongoDB', 'Redis', 'Docker', 'Kubernetes',
  'TypeScript', 'JavaScript', 'HTML', 'CSS', 'SCSS', 'Less'
]

// 项目列表数据
const projects = ref([
  {
    id: 1,
    name: 'user-management',
    description: '用户管理模块，包含用户注册、登录、权限管理等功能',
    status: '开发中',
    version: '1.2.0',
    technologies: ['Vue.js', 'Element Plus', 'Node.js', 'MySQL'],
    updatedAt: new Date('2024-01-15T10:30:00'),
    createdAt: new Date('2024-01-01T09:00:00'),
    files: [
      { name: 'user-management-v1.2.0.zip', type: 'zip', size: 2048576, updatedAt: new Date('2024-01-15T10:30:00') },
      { name: 'README.md', type: 'md', size: 4096, updatedAt: new Date('2024-01-15T09:15:00') },
      { name: 'CHANGELOG.md', type: 'md', size: 2048, updatedAt: new Date('2024-01-14T16:20:00') }
    ]
  },
  {
    id: 2,
    name: 'api-gateway',
    description: 'API网关服务，负责请求路由、认证和限流',
    status: '测试中',
    version: '2.1.0',
    technologies: ['Node.js', 'Express', 'Redis', 'Docker'],
    updatedAt: new Date('2024-01-14T16:45:00'),
    createdAt: new Date('2023-12-20T14:20:00'),
    files: [
      { name: 'api-gateway-v2.1.0.zip', type: 'zip', size: 5242880, updatedAt: new Date('2024-01-14T16:45:00') },
      { name: 'API-Documentation.md', type: 'md', size: 8192, updatedAt: new Date('2024-01-14T15:30:00') }
    ]
  },
  {
    id: 3,
    name: 'data-visualization',
    description: '数据可视化组件库，提供各种图表和报表功能',
    status: '已完成',
    version: '3.0.1',
    technologies: ['React', 'D3.js', 'TypeScript', 'Webpack'],
    updatedAt: new Date('2024-01-13T08:15:00'),
    createdAt: new Date('2023-11-15T11:30:00'),
    files: [
      { name: 'data-visualization-v3.0.1.zip', type: 'zip', size: 10485760, updatedAt: new Date('2024-01-13T08:15:00') },
      { name: 'README.md', type: 'md', size: 6144, updatedAt: new Date('2024-01-13T07:45:00') },
      { name: 'USAGE.md', type: 'md', size: 3072, updatedAt: new Date('2024-01-12T18:20:00') }
    ]
  },
  {
    id: 4,
    name: 'mobile-sdk',
    description: '移动端SDK，提供统一的API接口和工具函数',
    status: '已暂停',
    version: '1.0.0-beta',
    technologies: ['React Native', 'TypeScript', 'Jest'],
    updatedAt: new Date('2024-01-12T13:20:00'),
    createdAt: new Date('2023-10-01T16:45:00'),
    files: [
      { name: 'mobile-sdk-v1.0.0-beta.zip', type: 'zip', size: 8388608, updatedAt: new Date('2024-01-12T13:20:00') },
      { name: 'SDK-Guide.md', type: 'md', size: 5120, updatedAt: new Date('2024-01-12T12:45:00') }
    ]
  },
  {
    id: 5,
    name: 'admin-dashboard',
    description: '管理后台界面，提供系统监控和配置管理功能',
    status: '开发中',
    version: '2.3.0',
    technologies: ['Vue.js', 'Element Plus', 'ECharts', 'SCSS'],
    updatedAt: new Date('2024-01-11T09:30:00'),
    createdAt: new Date('2023-09-10T10:15:00'),
    files: [
      { name: 'admin-dashboard-v2.3.0.zip', type: 'zip', size: 15728640, updatedAt: new Date('2024-01-11T09:30:00') },
      { name: 'README.md', type: 'md', size: 7168, updatedAt: new Date('2024-01-11T08:45:00') },
      { name: 'INSTALL.md', type: 'md', size: 2560, updatedAt: new Date('2024-01-10T17:30:00') },
      { name: 'CONFIG.md', type: 'md', size: 4608, updatedAt: new Date('2024-01-10T16:15:00') }
    ]
  }
])

// 新建项目表单
const createForm = reactive({
  name: '',
  description: '',
  technologies: [],
  version: '',
  status: '开发中'
})

// 编辑项目表单
const editForm = reactive({
  name: '',
  description: '',
  technologies: [],
  version: '',
  status: ''
})

// 表单验证规则
const createRules = {
  name: [
    { required: true, message: '请输入项目名称', trigger: 'blur' },
    { min: 2, max: 50, message: '项目名称长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  status: [
    { required: true, message: '请选择项目状态', trigger: 'change' }
  ]
}

// 计算属性 - 过滤后的项目列表
const filteredProjects = computed(() => {
  if (!searchQuery.value) {
    return projects.value
  }

  const query = searchQuery.value.toLowerCase()
  return projects.value.filter(project =>
    project.name.toLowerCase().includes(query) ||
    (project.description && project.description.toLowerCase().includes(query)) ||
    (project.technologies && project.technologies.some(tech =>
      tech.toLowerCase().includes(query)
    ))
  )
})

// 方法
const goBack = () => {
  router.back()
}

const handleSearch = () => {
  // 搜索逻辑已通过计算属性实现
}

const getStatusType = (status) => {
  const statusMap = {
    '开发中': 'primary',
    '测试中': 'warning',
    '已完成': 'success',
    '已暂停': 'info'
  }
  return statusMap[status] || 'info'
}

const showCreateDialog = () => {
  resetCreateForm()
  createDialogVisible.value = true
}

const resetCreateForm = () => {
  createForm.name = ''
  createForm.description = ''
  createForm.technologies = []
  createForm.version = ''
  createForm.status = '开发中'
  if (proxy.$refs.createFormRef) {
    proxy.$refs.createFormRef.resetFields()
  }
}

const handleCreate = () => {
  proxy.$refs.createFormRef.validate((valid) => {
    if (valid) {
      createLoading.value = true

      // 模拟API调用
      setTimeout(() => {
        const newProject = {
          id: Date.now(),
          name: createForm.name,
          description: createForm.description,
          technologies: createForm.technologies,
          version: createForm.version,
          status: createForm.status,
          updatedAt: new Date(),
          createdAt: new Date()
        }

        projects.value.unshift(newProject)
        createDialogVisible.value = false
        createLoading.value = false
        ElMessage.success('项目添加成功')
        resetCreateForm()
      }, 1000)
    }
  })
}

const viewProject = (project) => {
  // 跳转到项目文件查看页面
  router.push({
    name: 'project-files',
    params: {
      repositoryId: route.params.id,
      projectId: project.id
    },
    query: {
      repositoryName: repositoryName.value,
      projectName: project.name
    }
  })
}

const editProject = (project) => {
  currentEditProject.value = project
  editForm.name = project.name
  editForm.description = project.description
  editForm.technologies = [...project.technologies]
  editForm.version = project.version
  editForm.status = project.status
  editDialogVisible.value = true
}

const handleEdit = () => {
  proxy.$refs.editFormRef.validate((valid) => {
    if (valid) {
      editLoading.value = true

      // 模拟API调用
      setTimeout(() => {
        const project = currentEditProject.value
        project.name = editForm.name
        project.description = editForm.description
        project.technologies = [...editForm.technologies]
        project.version = editForm.version
        project.status = editForm.status
        project.updatedAt = new Date()

        editDialogVisible.value = false
        editLoading.value = false
        ElMessage.success('项目更新成功')
      }, 1000)
    }
  })
}

const confirmDelete = (project) => {
  ElMessageBox.confirm(
    `确定要删除项目 "${project.name}" 吗？此操作不可撤销。`,
    '删除确认',
    {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'warning',
      confirmButtonClass: 'el-button--danger'
    }
  ).then(() => {
    deleteProject(project)
  }).catch(() => {
    ElMessage.info('已取消删除')
  })
}

const deleteProject = (project) => {
  loading.value = true

  // 模拟API调用
  setTimeout(() => {
    const index = projects.value.findIndex(p => p.id === project.id)
    if (index > -1) {
      projects.value.splice(index, 1)
    }
    loading.value = false
    ElMessage.success(`项目 ${project.name} 已删除`)
  }, 1000)
}

// 文件操作方法
const viewFile = (file) => {
  currentFile.value = file

  if (file.type === 'md') {
    // 模拟加载 Markdown 文件内容
    loadMarkdownContent(file)
    fileViewerVisible.value = true
  }
}

const downloadFile = (file) => {
  ElMessage.info(`正在下载文件: ${file.name}`)

  // 模拟下载过程
  setTimeout(() => {
    ElMessage.success(`文件 ${file.name} 下载完成`)
  }, 1500)

  // 实际下载逻辑
  // const link = document.createElement('a')
  // link.href = `/api/files/${file.id}/download`
  // link.download = file.name
  // link.click()
}

const loadMarkdownContent = (file) => {
  // 模拟不同 Markdown 文件的内容
  const markdownContents = {
    'README.md': `# ${currentViewProject.value?.name}

## 项目简介

${currentViewProject.value?.description}

## 技术栈

${currentViewProject.value?.technologies?.map(tech => `- ${tech}`).join('\n')}

## 版本信息

当前版本: v${currentViewProject.value?.version}

## 安装说明

\`\`\`bash
npm install ${currentViewProject.value?.name}
\`\`\`

## 使用方法

\`\`\`javascript
import { ${currentViewProject.value?.name} } from '${currentViewProject.value?.name}'

// 基本用法
const app = new ${currentViewProject.value?.name}()
app.init()
\`\`\`

## 贡献指南

1. Fork 本仓库
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

MIT License`,

    'CHANGELOG.md': `# 更新日志

## [${currentViewProject.value?.version}] - ${new Date().toISOString().split('T')[0]}

### 新增
- 添加了新的用户管理功能
- 支持批量操作
- 新增权限管理模块

### 修复
- 修复了登录状态异常的问题
- 解决了数据同步延迟的问题
- 优化了页面加载性能

### 变更
- 更新了 UI 设计
- 重构了核心模块
- 优化了代码结构

## [1.1.0] - 2024-01-01

### 新增
- 初始版本发布
- 基础功能实现`,

    'API-Documentation.md': `# API 文档

## 基础信息

- 基础URL: \`https://api.example.com/v1\`
- 认证方式: Bearer Token
- 数据格式: JSON

## 认证

所有API请求都需要在请求头中包含认证令牌：

\`\`\`
Authorization: Bearer YOUR_TOKEN_HERE
\`\`\`

## 用户管理

### 获取用户列表

\`\`\`http
GET /users
\`\`\`

**响应示例:**

\`\`\`json
{
  "code": 200,
  "data": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "status": "active"
    }
  ]
}
\`\`\`

### 创建用户

\`\`\`http
POST /users
\`\`\`

**请求参数:**

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| username | string | 是 | 用户名 |
| email | string | 是 | 邮箱地址 |
| password | string | 是 | 密码 |

## 错误码

| 错误码 | 描述 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |`,

    'USAGE.md': `# 使用指南

## 快速开始

### 1. 安装依赖

\`\`\`bash
npm install
\`\`\`

### 2. 配置环境

复制环境配置文件：

\`\`\`bash
cp .env.example .env
\`\`\`

编辑 \`.env\` 文件，配置必要的环境变量。

### 3. 启动项目

\`\`\`bash
npm run dev
\`\`\`

## 核心概念

### 组件系统

本项目采用组件化架构，每个组件都是独立的、可复用的。

### 状态管理

使用 Pinia 进行状态管理，支持模块化的状态组织。

### 路由系统

基于 Vue Router 4，支持动态路由和路由守卫。

## 最佳实践

1. **组件命名**: 使用 PascalCase
2. **文件组织**: 按功能模块组织文件
3. **代码风格**: 遵循 ESLint 规则
4. **提交规范**: 使用 Conventional Commits

## 常见问题

### Q: 如何添加新页面？

A: 在 \`src/views\` 目录下创建新的 Vue 文件，然后在路由配置中添加对应的路由。

### Q: 如何自定义主题？

A: 修改 \`src/assets/styles/variables.scss\` 文件中的变量值。`,

    'SDK-Guide.md': `# SDK 使用指南

## 概述

本 SDK 提供了完整的移动端开发工具集，支持 iOS 和 Android 平台。

## 安装

### React Native

\`\`\`bash
npm install @company/mobile-sdk
\`\`\`

### iOS (CocoaPods)

\`\`\`ruby
pod 'MobileSDK'
\`\`\`

### Android (Gradle)

\`\`\`gradle
implementation 'com.company:mobile-sdk:1.0.0'
\`\`\`

## 初始化

### JavaScript

\`\`\`javascript
import MobileSDK from '@company/mobile-sdk'

MobileSDK.init({
  apiKey: 'YOUR_API_KEY',
  environment: 'production'
})
\`\`\`

### iOS (Swift)

\`\`\`swift
import MobileSDK

MobileSDK.shared.initialize(
  apiKey: "YOUR_API_KEY",
  environment: .production
)
\`\`\`

### Android (Java)

\`\`\`java
import com.company.mobilesdk.MobileSDK;

MobileSDK.getInstance().initialize(
  "YOUR_API_KEY",
  Environment.PRODUCTION
);
\`\`\`

## 核心功能

### 用户认证

\`\`\`javascript
// 登录
const result = await MobileSDK.auth.login(username, password)

// 登出
await MobileSDK.auth.logout()

// 获取当前用户
const user = MobileSDK.auth.getCurrentUser()
\`\`\`

### 数据同步

\`\`\`javascript
// 同步数据
await MobileSDK.sync.syncData()

// 监听同步状态
MobileSDK.sync.onSyncStatusChange((status) => {
  console.log('同步状态:', status)
})
\`\`\`

## API 参考

详细的 API 文档请参考在线文档：https://docs.company.com/mobile-sdk`,

    'INSTALL.md': `# 安装指南

## 系统要求

- Node.js >= 16.0.0
- npm >= 8.0.0 或 yarn >= 1.22.0
- Git

## 安装步骤

### 1. 克隆仓库

\`\`\`bash
git clone https://github.com/company/admin-dashboard.git
cd admin-dashboard
\`\`\`

### 2. 安装依赖

使用 npm:
\`\`\`bash
npm install
\`\`\`

或使用 yarn:
\`\`\`bash
yarn install
\`\`\`

### 3. 环境配置

复制环境配置文件：
\`\`\`bash
cp .env.example .env
\`\`\`

编辑 \`.env\` 文件，配置以下变量：

\`\`\`env
# API 配置
VITE_API_BASE_URL=http://localhost:3000/api
VITE_API_TIMEOUT=10000

# 应用配置
VITE_APP_TITLE=管理后台
VITE_APP_VERSION=2.3.0

# 其他配置
VITE_ENABLE_MOCK=false
\`\`\`

### 4. 启动开发服务器

\`\`\`bash
npm run dev
\`\`\`

访问 http://localhost:8080 查看应用。

## 生产部署

### 构建

\`\`\`bash
npm run build
\`\`\`

### 部署到 Nginx

1. 将 \`dist\` 目录上传到服务器
2. 配置 Nginx:

\`\`\`nginx
server {
    listen 80;
    server_name your-domain.com;
    root /path/to/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
\`\`\`

## 故障排除

### 常见问题

1. **端口被占用**: 修改 \`vite.config.js\` 中的端口配置
2. **依赖安装失败**: 清除缓存后重新安装
3. **构建失败**: 检查 Node.js 版本是否符合要求`,

    'CONFIG.md': `# 配置说明

## 环境变量

### 开发环境 (.env.development)

\`\`\`env
# API 配置
VITE_API_BASE_URL=http://localhost:3000/api
VITE_API_TIMEOUT=10000

# 开发工具
VITE_ENABLE_MOCK=true
VITE_ENABLE_DEVTOOLS=true
\`\`\`

### 生产环境 (.env.production)

\`\`\`env
# API 配置
VITE_API_BASE_URL=https://api.production.com
VITE_API_TIMEOUT=5000

# 生产优化
VITE_ENABLE_MOCK=false
VITE_ENABLE_DEVTOOLS=false
\`\`\`

## 应用配置

### 主题配置

在 \`src/config/theme.js\` 中配置主题：

\`\`\`javascript
export default {
  primaryColor: '#409EFF',
  successColor: '#67C23A',
  warningColor: '#E6A23C',
  dangerColor: '#F56C6C',
  infoColor: '#909399'
}
\`\`\`

### 路由配置

在 \`src/router/index.js\` 中配置路由：

\`\`\`javascript
const routes = [
  {
    path: '/',
    component: Layout,
    children: [
      {
        path: 'dashboard',
        component: () => import('@/views/dashboard'),
        meta: { title: '仪表板', icon: 'dashboard' }
      }
    ]
  }
]
\`\`\`

### 权限配置

在 \`src/config/permission.js\` 中配置权限：

\`\`\`javascript
export const permissions = {
  USER_VIEW: 'user:view',
  USER_CREATE: 'user:create',
  USER_UPDATE: 'user:update',
  USER_DELETE: 'user:delete'
}
\`\`\`

## 构建配置

### Vite 配置

\`\`\`javascript
export default defineConfig({
  base: '/',
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false,
    minify: 'terser'
  }
})
\`\`\`

### 代理配置

\`\`\`javascript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
\`\`\``
  }

  fileContent.value = markdownContents[file.name] || `# ${file.name}\n\n文件内容加载中...`
}

// 计算属性 - 渲染 Markdown
const renderedMarkdown = computed(() => {
  // 简单的 Markdown 渲染（实际项目中建议使用 marked 或 markdown-it）
  return fileContent.value
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/\*\*(.*)\*\*/gim, '<strong>$1</strong>')
    .replace(/\*(.*)\*/gim, '<em>$1</em>')
    .replace(/```(\w+)?\n([\s\S]*?)```/gim, '<pre><code class="language-$1">$2</code></pre>')
    .replace(/`([^`]+)`/gim, '<code>$1</code>')
    .replace(/^\- (.*$)/gim, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
    .replace(/\n/gim, '<br>')
})

// 工具函数
const formatTime = (date) => {
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days === 0) {
    const hours = Math.floor(diff / (1000 * 60 * 60))
    if (hours === 0) {
      const minutes = Math.floor(diff / (1000 * 60))
      return minutes <= 0 ? '刚刚' : `${minutes} 分钟前`
    }
    return `${hours} 小时前`
  } else if (days === 1) {
    return '昨天'
  } else if (days < 7) {
    return `${days} 天前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}

// 生命周期
onMounted(() => {
  // 获取仓库名称
  repositoryName.value = route.query.name || '项目列表'

  // 可以根据路由参数加载对应的项目数据
  // loadProjects(route.params.id)
})
</script>

<style scoped lang="scss">
.project-overview {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

// 页面头部
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  .header-left {
    display: flex;
    align-items: center;
    gap: 16px;

    .back-button {
      padding: 8px 12px;
      font-size: 14px;

      .el-icon {
        margin-right: 4px;
      }
    }

    .page-title {
      margin: 0;
      font-size: 24px;
      font-weight: 600;
      color: #303133;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 12px;

    .search-input {
      width: 250px;

      :deep(.el-input__wrapper) {
        border-radius: 6px;
        height: 32px;
      }

      :deep(.el-input__inner) {
        height: 32px;
        line-height: 32px;
        font-size: 13px;
      }
    }

    .el-button {
      border-radius: 6px;
      font-weight: 500;
      height: 32px;
      padding: 0 12px;
      font-size: 13px;
    }
  }
}

// 项目列表
.project-list {
  .empty-state {
    text-align: center;
    padding: 60px 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .project-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
  }
}

// 项目卡片
.project-card {
  border-radius: 6px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  }

  :deep(.el-card__body) {
    padding: 16px;
  }

  .card-header {
    margin-bottom: 12px;

    .project-info {
      .project-name-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;

        .project-name {
          margin: 0;
          font-size: 16px;
          font-weight: 600;
          color: #303133;
        }

        .status-tag {
          font-size: 11px;
        }
      }

      .project-description {
        margin: 0 0 8px 0;
        color: #606266;
        font-size: 13px;
        line-height: 1.4;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        min-height: 36px;
      }

      .project-tech {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;

        .tech-tag {
          font-size: 10px;
          padding: 2px 6px;
          height: auto;
          line-height: 1.2;
        }
      }
    }
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 12px;
    border-top: 1px solid #f0f2f5;

    .project-meta {
      display: flex;
      flex-direction: column;
      gap: 4px;
      align-items: flex-start;

      .update-time,
      .project-version {
        display: flex;
        align-items: center;
        gap: 4px;
        color: #909399;
        font-size: 11px;

        .el-icon {
          font-size: 12px;
        }
      }
    }

    .project-actions {
      display: flex;
      gap: 6px;

      .el-button {
        width: 28px;
        height: 28px;

        .el-icon {
          font-size: 12px;
        }
      }
    }
  }
}

// 对话框样式
:deep(.el-dialog) {
  border-radius: 8px;

  .el-dialog__header {
    padding: 20px 20px 10px;
    border-bottom: 1px solid #f0f2f5;

    .el-dialog__title {
      font-size: 18px;
      font-weight: 600;
      color: #303133;
    }
  }

  .el-dialog__body {
    padding: 20px;
  }

  .el-dialog__footer {
    padding: 10px 20px 20px;
    border-top: 1px solid #f0f2f5;
  }
}

// 表单样式
.el-form {
  .el-form-item {
    margin-bottom: 20px;

    :deep(.el-input__wrapper) {
      border-radius: 6px;
    }

    :deep(.el-textarea__inner) {
      border-radius: 6px;
    }

    :deep(.el-select) {
      width: 100%;
    }
  }
}

// 响应式设计
@media (max-width: 1200px) {
  .project-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .project-overview {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;

    .header-left {
      justify-content: flex-start;
    }

    .header-right {
      flex-direction: column;
      gap: 12px;

      .search-input {
        width: 100%;
      }
    }
  }

  .project-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .project-card {
    .card-footer {
      .project-meta {
        flex-direction: row;
        gap: 12px;
      }

      .project-actions {
        gap: 4px;
      }
    }
  }
}

// 加载动画
.project-list {
  position: relative;

  &.el-loading-parent--relative {
    .el-loading-mask {
      border-radius: 8px;
    }
  }
}

// 动画效果
.project-card {
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 技术标签样式优化
.tech-tag {
  background-color: #f0f2f5 !important;
  color: #606266 !important;
  border: none !important;
}

// 文件列表样式
.file-list {
  .file-name {
    display: flex;
    align-items: center;
    gap: 8px;

    .file-icon {
      font-size: 16px;
      color: #409eff;
    }
  }

  :deep(.el-table) {
    .el-table__row {
      &:hover {
        background-color: #f5f7fa;
      }
    }
  }
}

// 文件查看器样式
.file-viewer-dialog {
  :deep(.el-dialog) {
    max-height: 90vh;

    .el-dialog__body {
      max-height: 70vh;
      overflow-y: auto;
      padding: 20px;
    }
  }
}

.file-content {
  .markdown-content {
    .markdown-body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
      font-size: 14px;
      line-height: 1.6;
      color: #24292e;

      h1, h2, h3, h4, h5, h6 {
        margin-top: 24px;
        margin-bottom: 16px;
        font-weight: 600;
        line-height: 1.25;
        color: #1f2328;
      }

      h1 {
        font-size: 2em;
        border-bottom: 1px solid #d0d7de;
        padding-bottom: 0.3em;
      }

      h2 {
        font-size: 1.5em;
        border-bottom: 1px solid #d0d7de;
        padding-bottom: 0.3em;
      }

      h3 {
        font-size: 1.25em;
      }

      p {
        margin-bottom: 16px;
      }

      code {
        padding: 0.2em 0.4em;
        margin: 0;
        font-size: 85%;
        background-color: #f6f8fa;
        border-radius: 6px;
        font-family: ui-monospace, SFMono-Regular, 'SF Mono', Consolas, 'Liberation Mono', Menlo, monospace;
      }

      pre {
        padding: 16px;
        overflow: auto;
        font-size: 85%;
        line-height: 1.45;
        background-color: #f6f8fa;
        border-radius: 6px;
        margin-bottom: 16px;

        code {
          padding: 0;
          margin: 0;
          background-color: transparent;
          border-radius: 0;
          font-size: 100%;
        }
      }

      ul, ol {
        padding-left: 2em;
        margin-bottom: 16px;

        li {
          margin-bottom: 0.25em;
        }
      }

      table {
        border-spacing: 0;
        border-collapse: collapse;
        margin-bottom: 16px;
        width: 100%;

        th, td {
          padding: 6px 13px;
          border: 1px solid #d0d7de;
        }

        th {
          background-color: #f6f8fa;
          font-weight: 600;
        }

        tr:nth-child(2n) {
          background-color: #f6f8fa;
        }
      }

      blockquote {
        padding: 0 1em;
        color: #656d76;
        border-left: 0.25em solid #d0d7de;
        margin-bottom: 16px;

        > :first-child {
          margin-top: 0;
        }

        > :last-child {
          margin-bottom: 0;
        }
      }

      strong {
        font-weight: 600;
      }

      em {
        font-style: italic;
      }
    }
  }
}

// 滚动条样式
.file-content {
  ::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }

  ::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 4px;
  }

  ::-webkit-scrollbar-thumb {
    background: #c1c1c1;
    border-radius: 4px;

    &:hover {
      background: #a8a8a8;
    }
  }
}
</style>
