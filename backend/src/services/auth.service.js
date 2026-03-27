const jwt = require('jsonwebtoken');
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

async function mpLogin({ wechat_openid, phone, user_id }) {
  const where = {
    status: 1,
    role: 'customer'
  };

  if (user_id) {
    where.id = user_id;
  } else if (wechat_openid) {
    where.wechat_openid = wechat_openid;
  } else if (phone) {
    where.phone = phone;
  } else {
    throw new ApiError(400, '小程序登录需要传 wechat_openid、phone 或 user_id');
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
  getCurrentUser
};
