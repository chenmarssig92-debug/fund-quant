-- 创建数据库
CREATE DATABASE IF NOT EXISTS fund_quant DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE fund_quant;

-- 基金基本信息表
CREATE TABLE IF NOT EXISTS fund_info (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fund_code VARCHAR(10) NOT NULL UNIQUE COMMENT '基金代码',
    fund_name VARCHAR(100) COMMENT '基金名称',
    fund_type VARCHAR(20) COMMENT '基金类型: gp-股票型/hh-混合型/zq-债券型/zs-指数型/qdii-QDII',
    fund_type_name VARCHAR(50) COMMENT '基金类型名称',
    establish_date DATE COMMENT '成立日期',
    manager VARCHAR(100) COMMENT '基金经理',
    company VARCHAR(100) COMMENT '基金公司',
    scale DECIMAL(15,2) COMMENT '基金规模(亿元)',
    status VARCHAR(20) DEFAULT 'active' COMMENT '状态: active-正常/suspended-暂停/liquidated-清盘',
    last_update DATE COMMENT '最后更新日期',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_fund_code (fund_code),
    INDEX idx_fund_type (fund_type),
    INDEX idx_status (status),
    INDEX idx_last_update (last_update)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='基金基本信息表';

-- 每日交易数据表 (净值数据) - 参考文档中的 daily_trans 表
CREATE TABLE IF NOT EXISTS daily_trans (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    fund_code VARCHAR(10) NOT NULL COMMENT '基金代码',
    nav_date DATE NOT NULL COMMENT '净值日期',
    unit_nav DECIMAL(10,4) COMMENT '单位净值',
    accumulated_nav DECIMAL(10,4) COMMENT '累计净值',
    daily_growth_rate DECIMAL(8,4) COMMENT '日增长率(%)',
    subscription_status VARCHAR(10) COMMENT '申购状态',
    redemption_status VARCHAR(10) COMMENT '赎回状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_fund_date (fund_code, nav_date),
    INDEX idx_fund_code (fund_code),
    INDEX idx_nav_date (nav_date),
    INDEX idx_fund_date (fund_code, nav_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日净值数据表';

-- 计算中间结果表 - 参考文档中的 daily_calc 表
CREATE TABLE IF NOT EXISTS daily_calc (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    fund_code VARCHAR(10) NOT NULL COMMENT '基金代码',
    calc_date DATE NOT NULL COMMENT '计算日期',
    
    -- 收益率指标
    return_1m DECIMAL(10,4) COMMENT '前1月收益率(%)',
    return_2m DECIMAL(10,4) COMMENT '前2月收益率(%)',
    return_3m DECIMAL(10,4) COMMENT '前3月收益率(%)',
    return_6m DECIMAL(10,4) COMMENT '前6月收益率(%)',
    return_1y DECIMAL(10,4) COMMENT '前1年收益率(%)',
    return_2y DECIMAL(10,4) COMMENT '前2年收益率(%)',
    return_3y DECIMAL(10,4) COMMENT '前3年收益率(%)',
    return_5y DECIMAL(10,4) COMMENT '前5年收益率(%)',
    
    -- 风险指标
    max_drawdown DECIMAL(10,4) COMMENT '最大回撤(%)',
    volatility DECIMAL(10,4) COMMENT '年化波动率(%)',
    downside_risk DECIMAL(10,4) COMMENT '下行风险(%)',
    
    -- 风险调整收益指标
    sharpe_ratio DECIMAL(10,4) COMMENT '夏普比率',
    sortino_ratio DECIMAL(10,4) COMMENT '索提诺比率',
    calmar_ratio DECIMAL(10,4) COMMENT '卡玛比率',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_fund_calc_date (fund_code, calc_date),
    INDEX idx_fund_code (fund_code),
    INDEX idx_calc_date (calc_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='计算中间结果表';

-- 最终结果集表 - 参考文档中的 result_set 表
CREATE TABLE IF NOT EXISTS result_set (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fund_code VARCHAR(10) NOT NULL UNIQUE COMMENT '基金代码',
    fund_name VARCHAR(100) COMMENT '基金名称',
    fund_type VARCHAR(20) COMMENT '基金类型',
    scale DECIMAL(15,2) COMMENT '基金规模',
    
    -- 收益率指标
    return_1m DECIMAL(10,4) COMMENT '前1月收益率(%)',
    return_2m DECIMAL(10,4) COMMENT '前2月收益率(%)',
    return_3m DECIMAL(10,4) COMMENT '前3月收益率(%)',
    return_6m DECIMAL(10,4) COMMENT '前6月收益率(%)',
    return_1y DECIMAL(10,4) COMMENT '前1年收益率(%)',
    return_2y DECIMAL(10,4) COMMENT '前2年收益率(%)',
    return_3y DECIMAL(10,4) COMMENT '前3年收益率(%)',
    return_5y DECIMAL(10,4) COMMENT '前5年收益率(%)',
    
    -- 风险指标
    max_drawdown DECIMAL(10,4) COMMENT '最大回撤(%)',
    volatility DECIMAL(10,4) COMMENT '年化波动率(%)',
    downside_risk DECIMAL(10,4) COMMENT '下行风险(%)',
    
    -- 风险调整收益指标
    sharpe_ratio DECIMAL(10,4) COMMENT '夏普比率',
    sortino_ratio DECIMAL(10,4) COMMENT '索提诺比率',
    calmar_ratio DECIMAL(10,4) COMMENT '卡玛比率',
    
    -- 其他指标
    win_rate DECIMAL(10,4) COMMENT '胜率(%)',
    avg_gain DECIMAL(10,4) COMMENT '平均盈利(%)',
    avg_loss DECIMAL(10,4) COMMENT '平均亏损(%)',
    profit_loss_ratio DECIMAL(10,4) COMMENT '盈亏比',
    
    -- 稳定性指标
    positive_days INT COMMENT '正收益天数',
    negative_days INT COMMENT '负收益天数',
    consecutive_gains INT COMMENT '最大连续盈利天数',
    consecutive_losses INT COMMENT '最大连续亏损天数',
    
    -- 综合评分
    score_return DECIMAL(10,4) COMMENT '收益得分',
    score_risk DECIMAL(10,4) COMMENT '风险得分',
    score_stability DECIMAL(10,4) COMMENT '稳定性得分',
    score_total DECIMAL(10,4) COMMENT '综合得分',
    
    data_start_date DATE COMMENT '数据起始日期',
    data_end_date DATE COMMENT '数据结束日期',
    data_days INT COMMENT '数据天数',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_fund_code (fund_code),
    INDEX idx_fund_type (fund_type),
    INDEX idx_score_total (score_total),
    INDEX idx_return_1y (return_1y),
    INDEX idx_data_end_date (data_end_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='量化分析结果表';

-- 爬取日志表
CREATE TABLE IF NOT EXISTS crawl_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    fund_code VARCHAR(10) COMMENT '基金代码',
    crawl_type VARCHAR(20) COMMENT '爬取类型: info-基本信息/nav-净值数据',
    status VARCHAR(20) COMMENT '状态: success-成功/failed-失败',
    records_count INT COMMENT '记录数量',
    error_message TEXT COMMENT '错误信息',
    crawl_date DATE COMMENT '爬取日期',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_fund_code (fund_code),
    INDEX idx_crawl_date (crawl_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='爬取日志表';
