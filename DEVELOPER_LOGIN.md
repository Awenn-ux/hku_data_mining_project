# 开发者登录功能说明

## ✅ 功能已实现

开发者登录功能已经完成，包括：

1. **后端 API**: `/api/auth/dev-login` (POST)
2. **前端按钮**: 登录页面上的"开发者登录"按钮
3. **自动创建用户**: 首次使用会自动创建测试用户 `dev@hku.hk`

## 🔧 如果看不到开发者登录按钮

### 方法 1: 清除浏览器缓存（推荐）

1. **Chrome/Edge**: 按 `Ctrl + Shift + R` (Windows/Linux) 或 `Cmd + Shift + R` (Mac)
2. **Firefox**: 按 `Ctrl + F5` (Windows/Linux) 或 `Cmd + Shift + R` (Mac)
3. **或者**: 打开开发者工具 (F12) → 右键刷新按钮 → 选择"清空缓存并硬性重新加载"

### 方法 2: 检查页面是否正确加载

1. 打开浏览器开发者工具 (F12)
2. 查看 Console 标签页是否有错误
3. 查看 Network 标签页，确认 `index-ddsEzm0l.js` 文件已加载

### 方法 3: 验证构建文件

前端已重新构建，新的构建文件包含开发者登录按钮。如果仍然看不到：

1. 确认访问的是 `http://localhost:3000`
2. 检查浏览器控制台是否有 JavaScript 错误
3. 尝试无痕模式访问

## 📍 按钮位置

开发者登录按钮位于登录页面的右侧卡片中，在"Microsoft 账号登录"按钮下方：

```
┌─────────────────────────┐
│   Microsoft 账号登录    │
├─────────────────────────┤
│   开发者登录            │  ← 这里
│   (Code 图标)           │
└─────────────────────────┘
```

## 🎯 使用方法

1. 访问 `http://localhost:3000`
2. 点击"开发者登录"按钮
3. 系统会自动：
   - 创建或使用测试用户 `dev@hku.hk`
   - 生成 JWT token
   - 跳转到聊天页面

## ⚠️ 注意事项

- 开发者登录无需 Microsoft Graph API 配置
- 测试用户邮箱: `dev@hku.hk`
- 首次使用会自动创建用户
- 适用于开发和测试环境

## 🔍 故障排查

如果按钮仍然不显示，请检查：

1. **前端构建时间**:
   ```bash
   ls -lh frontend/dist/index.html
   ```
   应该显示最新的构建时间

2. **后端服务状态**:
   ```bash
   curl http://localhost:3000/api/system/health
   ```

3. **前端文件访问**:
   ```bash
   curl http://localhost:3000/assets/index-ddsEzm0l.js | head -1
   ```
   应该返回 JavaScript 代码

4. **浏览器控制台**: 查看是否有 JavaScript 错误或网络错误

## 📝 技术细节

- **后端端点**: `POST /api/auth/dev-login`
- **前端方法**: `apiService.devLogin()`
- **用户邮箱**: `dev@hku.hk`
- **用户名称**: `开发测试用户`

