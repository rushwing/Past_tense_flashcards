import time

# 艾宾浩斯复习间隔 (单位: 秒)
# 0: 新词/错误 (立即), 1: 5分钟, 2: 30分钟, 3: 12小时, 4: 1天, 5: 2天, 6: 4天, 7: 7天, 8: 15天
INTERVALS = [0, 300, 1800, 43200, 86400, 172800, 345600, 604800, 1296000]


def calculate_next_review(current_level: int, is_correct: bool):
    """
    计算下一次复习时间
    :param current_level: 当前熟练度等级 (0-8)
    :param is_correct: 本次回答是否正确
    :return: (next_review_timestamp, new_level)
    """
    now = time.time()

    if not is_correct:
        # 答错：进入错题本模式，等级重置为 0 (或 1)，立即复习
        return now, 0

    # 答对：等级 + 1，但不能超过最大等级
    new_level = min(current_level + 1, len(INTERVALS) - 1)
    next_review = now + INTERVALS[new_level]

    return next_review, new_level
