const jwt = require('jsonwebtoken');
const axios = require('axios');
const { Op } = require('sequelize');
const config = require('../config/env');
const ApiError = require('../utils/ApiError');
const { User, Merchant } = require('../models');

function buildToken(user, client) {
  return jwt.sign(
    {
      user_id: user.id,
      role: user.role,
      merchant_id: user.merchant_id || null,
      nickname: user.nickname,
      client
    },
    config.jwtSecret,
    { expiresIn: '7d' }
  );
}

async function getWechatOpenId(jsCode) {
  const code = jsCode ? String(jsCode).trim() : '';
  if (!code || !config.wechat.appId || !config.wechat.appSecret) {
    return '';
  }

  const response = await axios.get('https://api.weixin.qq.com/sns/jscode2session', {
    params: {
      appid: config.wechat.appId,
      secret: config.wechat.appSecret,
      js_code: code,
      grant_type: 'authorization_code'
    },
    timeout: 8000
  });

  const data = response.data || {};
  if (data.errcode) {
    throw new ApiError(502, data.errmsg || '微信登录凭证校验失败');
  }

  return data.openid ? String(data.openid) : '';
}

async function resolveMiniProgramOpenId({ js_code, wechat_openid }) {
  const openidFromWechat = await getWechatOpenId(js_code);
  if (openidFromWechat) {
    return openidFromWechat;
  }
  return wechat_openid ? String(wechat_openid).trim() : '';
}

async function webLogin({ phone, user_id }) {
  const where = {
    status: 1,
    role: {
      [Op.in]: ['staff', 'admin']
    },
    merchant_id: {
      [Op.ne]: null
    }
  };

  if (user_id) {
    where.id = user_id;
  } else if (phone) {
    where.phone = phone;
  } else {
    throw new ApiError(400, 'web 登录需要传 phone 或 user_id');
  }

  const user = await User.findOne({
    where,
    include: [{ model: Merchant, as: 'merchant', attributes: ['id', 'name', 'status'] }]
  });

  if (!user) {
    throw new ApiError(404, '未找到商家员工账号');
  }

  if (!user.merchant || user.merchant.status !== 1) {
    throw new ApiError(400, '所属商家不存在或已禁用');
  }

  return {
    token: buildToken(user, 'web'),
    user: user.toJSON()
  };
}

async function mpLogin({ js_code, wechat_openid, phone, user_id }) {
  const where = {
    status: 1,
    role: 'customer'
  };
  const resolvedOpenId = await resolveMiniProgramOpenId({ js_code, wechat_openid });

  if (user_id) {
    where.id = user_id;
  } else if (resolvedOpenId) {
    where.wechat_openid = resolvedOpenId;
  } else if (phone) {
    where.phone = phone;
  } else {
    throw new ApiError(400, '小程序登录需要微信登录凭证或手机号');
  }

  const user = await User.findOne({ where });
  if (!user) {
    throw new ApiError(404, '未找到小程序客户账号');
  }

  return {
    token: buildToken(user, 'mp'),
    user: user.toJSON()
  };
}

async function mpRegister({ js_code, wechat_openid, phone, nickname, avatar_url }) {
  const openid = await resolveMiniProgramOpenId({ js_code, wechat_openid });
  const mobile = phone ? String(phone).trim() : '';

  if (!openid && !mobile) {
    throw new ApiError(400, '需要微信登录凭证或手机号');
  }

  let user = null;
  if (openid) {
    user = await User.findOne({
      where: {
        role: 'customer',
        status: 1,
        wechat_openid: openid
      }
    });
  } else if (mobile) {
    user = await User.findOne({
      where: {
        role: 'customer',
        status: 1,
        phone: mobile
      }
    });
  }
  let is_new = false;

  if (!user) {
    user = await User.create({
      merchant_id: null,
      role: 'customer',
      nickname: nickname ? String(nickname).trim() : '智能家居用户',
      phone: mobile || null,
      wechat_openid: openid || null,
      avatar_url: avatar_url ? String(avatar_url).trim() : null,
      status: 1
    });
    is_new = true;
  } else {
    const updatePayload = {};
    if (nickname && nickname !== user.nickname) {
      updatePayload.nickname = String(nickname).trim();
    }
    if (avatar_url && avatar_url !== user.avatar_url) {
      updatePayload.avatar_url = String(avatar_url).trim();
    }
    if (openid && !user.wechat_openid) {
      updatePayload.wechat_openid = openid;
    }
    if (mobile && !user.phone) {
      updatePayload.phone = mobile;
    }
    if (Object.keys(updatePayload).length) {
      await user.update(updatePayload);
    }
  }

  return {
    token: buildToken(user, 'mp'),
    user: user.toJSON(),
    is_new
  };
}

async function getCurrentUser(auth) {
  const user = await User.findByPk(auth.user_id, {
    include: [{ model: Merchant, as: 'merchant', attributes: ['id', 'name', 'status'] }]
  });

  if (!user) {
    throw new ApiError(404, '当前用户不存在');
  }

  return user;
}

module.exports = {
  webLogin,
  mpLogin,
  mpRegister,
  getCurrentUser
};
