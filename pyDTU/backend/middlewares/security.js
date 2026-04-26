const rateLimit = require('express-rate-limit');

// 请求频率限制
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15分钟
  max: 100, // 每个IP在15分钟内最多请求100次
  message: {
    code: 429,
    msg: '请求过于频繁，请稍后再试'
  },
  standardHeaders: true,
  legacyHeaders: false,
});

// 安全头设置
const securityHeaders = (req, res, next) => {
  // 设置X-Content-Type-Options
  res.setHeader('X-Content-Type-Options', 'nosniff');
  
  // 设置X-Frame-Options
  res.setHeader('X-Frame-Options', 'SAMEORIGIN');
  
  // 设置X-XSS-Protection
  res.setHeader('X-XSS-Protection', '1; mode=block');
  
  // 设置Referrer-Policy
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  
  next();
};

module.exports = {
  limiter,
  securityHeaders
};