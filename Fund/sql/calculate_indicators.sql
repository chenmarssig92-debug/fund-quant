-- 量化指标计算脚本
-- 计算前1月、前2月、前3月等收益率指标

USE fund_quant;

-- 清空中间计算表
TRUNCATE TABLE daily_calc;

-- 计算每只基金的收益率指标
INSERT INTO daily_calc (fund_code, calc_date, nav_return_1m, nav_return_2m, nav_return_3m, nav_return_6m, nav_return_1y)
SELECT 
    t1.fund_code,
    t1.nav_date as calc_date,
    -- 前1月收益率
    ROUND((t1.unit_nav - COALESCE(t2.unit_nav, t1.unit_nav)) / COALESCE(t2.unit_nav, t1.unit_nav) * 100, 4) as nav_return_1m,
    -- 前2月收益率
    ROUND((t1.unit_nav - COALESCE(t3.unit_nav, t1.unit_nav)) / COALESCE(t3.unit_nav, t1.unit_nav) * 100, 4) as nav_return_2m,
    -- 前3月收益率
    ROUND((t1.unit_nav - COALESCE(t4.unit_nav, t1.unit_nav)) / COALESCE(t4.unit_nav, t1.unit_nav) * 100, 4) as nav_return_3m,
    -- 前6月收益率
    ROUND((t1.unit_nav - COALESCE(t5.unit_nav, t1.unit_nav)) / COALESCE(t5.unit_nav, t1.unit_nav) * 100, 4) as nav_return_6m,
    -- 前1年收益率
    ROUND((t1.unit_nav - COALESCE(t6.unit_nav, t1.unit_nav)) / COALESCE(t6.unit_nav, t1.unit_nav) * 100, 4) as nav_return_1y
FROM daily_trans t1
-- 前1月
LEFT JOIN daily_trans t2 ON t1.fund_code = t2.fund_code 
    AND t2.nav_date = DATE_SUB(t1.nav_date, INTERVAL 1 MONTH)
-- 前2月
LEFT JOIN daily_trans t3 ON t1.fund_code = t3.fund_code 
    AND t3.nav_date = DATE_SUB(t1.nav_date, INTERVAL 2 MONTH)
-- 前3月
LEFT JOIN daily_trans t4 ON t1.fund_code = t4.fund_code 
    AND t4.nav_date = DATE_SUB(t1.nav_date, INTERVAL 3 MONTH)
-- 前6月
LEFT JOIN daily_trans t5 ON t1.fund_code = t5.fund_code 
    AND t5.nav_date = DATE_SUB(t1.nav_date, INTERVAL 6 MONTH)
-- 前1年
LEFT JOIN daily_trans t6 ON t1.fund_code = t6.fund_code 
    AND t6.nav_date = DATE_SUB(t1.nav_date, INTERVAL 1 YEAR)
WHERE t1.nav_date >= DATE_SUB(CURDATE(), INTERVAL 3 YEAR);

-- 计算最大回撤
UPDATE daily_calc dc
SET max_drawdown = (
    SELECT ROUND(MAX(drawdown), 4)
    FROM (
        SELECT 
            t1.fund_code,
            t1.nav_date,
            ROUND((t1.unit_nav - MAX(t2.unit_nav)) / MAX(t2.unit_nav) * 100, 4) as drawdown
        FROM daily_trans t1
        JOIN daily_trans t2 ON t1.fund_code = t2.fund_code 
            AND t2.nav_date <= t1.nav_date
        WHERE t1.fund_code = dc.fund_code
        GROUP BY t1.fund_code, t1.nav_date, t1.unit_nav
    ) as dd
);

-- 计算波动率 (年化)
UPDATE daily_calc dc
SET volatility = (
    SELECT ROUND(STDDEV(daily_return) * SQRT(252), 4)
    FROM (
        SELECT 
            fund_code,
            nav_date,
            (unit_nav - LAG(unit_nav) OVER (PARTITION BY fund_code ORDER BY nav_date)) / 
            LAG(unit_nav) OVER (PARTITION BY fund_code ORDER BY nav_date) as daily_return
        FROM daily_trans
        WHERE fund_code = dc.fund_code
    ) as dr
    WHERE daily_return IS NOT NULL
);

-- 更新最终结果表
TRUNCATE TABLE result_set;

INSERT INTO result_set (
    fund_code, fund_name, fund_type, scale,
    return_1m, return_2m, return_3m, return_6m, return_1y,
    max_drawdown, volatility,
    data_start_date, data_end_date, data_days
)
SELECT 
    fi.fund_code,
    fi.fund_name,
    fi.fund_type,
    fi.scale,
    dc_latest.nav_return_1m,
    dc_latest.nav_return_2m,
    dc_latest.nav_return_3m,
    dc_latest.nav_return_6m,
    dc_latest.nav_return_1y,
    dc_latest.max_drawdown,
    dc_latest.volatility,
    dt_min.min_date,
    dt_max.max_date,
    DATEDIFF(dt_max.max_date, dt_min.min_date)
FROM fund_info fi
-- 最新计算结果
LEFT JOIN (
    SELECT fund_code, calc_date, nav_return_1m, nav_return_2m, nav_return_3m, 
           nav_return_6m, nav_return_1y, max_drawdown, volatility
    FROM daily_calc
    WHERE (fund_code, calc_date) IN (
        SELECT fund_code, MAX(calc_date)
        FROM daily_calc
        GROUP BY fund_code
    )
) dc_latest ON fi.fund_code = dc_latest.fund_code
-- 数据起始日期
LEFT JOIN (
    SELECT fund_code, MIN(nav_date) as min_date
    FROM daily_trans
    GROUP BY fund_code
) dt_min ON fi.fund_code = dt_min.fund_code
-- 数据结束日期
LEFT JOIN (
    SELECT fund_code, MAX(nav_date) as max_date
    FROM daily_trans
    GROUP BY fund_code
) dt_max ON fi.fund_code = dt_max.fund_code;

-- 计算夏普比率 (假设无风险利率为3%)
UPDATE result_set
SET sharpe_ratio = ROUND((return_1y - 3) / NULLIF(volatility, 0), 4)
WHERE volatility > 0 AND return_1y IS NOT NULL;

-- 计算卡玛比率
UPDATE result_set
SET calmar_ratio = ROUND(return_1y / NULLIF(ABS(max_drawdown), 0), 4)
WHERE max_drawdown < 0 AND return_1y IS NOT NULL;

-- 计算综合得分
UPDATE result_set
SET 
    score_return = ROUND((COALESCE(return_1y, 0) * 0.4 + COALESCE(return_6m, 0) * 0.3 + COALESCE(return_3m, 0) * 0.3), 4),
    score_risk = ROUND((100 - COALESCE(ABS(max_drawdown), 100)) * 0.5 + (100 - COALESCE(volatility, 100)) * 0.5, 4),
    score_stability = ROUND((COALESCE(sharpe_ratio, 0) * 30 + COALESCE(calmar_ratio, 0) * 30 + (100 - COALESCE(ABS(max_drawdown), 100)) * 0.4), 4);

UPDATE result_set
SET score_total = ROUND(score_return * 0.4 + score_risk * 0.3 + score_stability * 0.3, 4);
