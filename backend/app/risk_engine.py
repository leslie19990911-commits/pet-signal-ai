RISK_ORDER = {"green": 0, "yellow": 1, "orange": 2, "red": 3}


def _max_level(current, candidate):
    return candidate if RISK_ORDER[candidate] > RISK_ORDER[current] else current


def _average_litter_count(pet, history):
    counts = [
        int(item.get("litter_count", 0))
        for item in history
        if str(item.get("litter_count", "")).isdigit()
    ]
    if counts:
        return sum(counts) / len(counts)
    normal = pet.get("normal_litter_count") or 3
    try:
        return float(normal)
    except (TypeError, ValueError):
        return 3.0


def analyze_risk(pet, history, today):
    litter_count = int(today.get("litter_count") or 0)
    urine_size = today.get("urine_size", "unknown")
    food = today.get("food", "normal")
    water = today.get("water", "normal")
    energy = today.get("energy", "normal")
    vomit = today.get("vomit", "none")
    baseline_litter = _average_litter_count(pet, history)

    level = "green"
    risk_type = "正常波动"
    signals = []
    actions = ["继续保持每日记录，观察饮食、饮水、猫砂盆和精神状态。"]

    if litter_count >= max(5, baseline_litter + 2):
        level = _max_level(level, "yellow")
        risk_type = "行为变化关注"
        signals.append(f"猫砂盆次数增加：平时约 {baseline_litter:.1f} 次，今天记录为 {litter_count} 次。")

    if urine_size == "small":
        level = _max_level(level, "yellow")
        signals.append("尿团变小：需要继续观察排尿是否顺畅。")

    if litter_count >= 5 and urine_size == "small":
        level = _max_level(level, "orange")
        risk_type = "泌尿异常关注"
        actions = [
            "未来 12 小时重点观察是否能正常排尿，并记录尿团大小。",
            "拍照保存猫砂结团情况，方便问诊时说明。",
            "如果频繁进出猫砂盆但尿量很少或没有尿，建议尽快咨询宠物医生。",
        ]

    if litter_count >= 5 and urine_size == "none":
        level = _max_level(level, "red")
        risk_type = "高风险排尿信号"
        signals.append("频繁进猫砂盆但没有看到尿团，这是需要高度重视的组合信号。")
        actions = [
            "建议尽快联系宠物医生或前往线下宠物医院。",
            "不要自行喂药，先记录排尿、精神、饮食和疼痛表现。",
            "带上最近记录和猫砂照片，帮助医生快速判断。",
        ]

    if food in {"less", "none"}:
        level = _max_level(level, "yellow")
        signals.append("进食下降：今天记录的食欲低于平时。")

    if food == "none" and vomit == "many":
        level = _max_level(level, "red")
        risk_type = "高风险全身状态信号"
        actions = [
            "完全不吃并多次呕吐时，不建议长期观察，建议尽快联系宠物医生。",
            "记录呕吐次数、颜色、是否饮水和精神状态。",
        ]

    if water == "more":
        level = _max_level(level, "yellow")
        signals.append("饮水增多：如果持续多天，需要结合排尿和精神状态继续观察。")

    if energy in {"low", "hiding", "irritable"}:
        level = _max_level(level, "yellow")
        signals.append("精神状态下降：今天记录为安静、躲藏或烦躁。")

    if not signals:
        signals.append("今日记录和日常基线相比没有明显异常。")

    label_map = {
        "green": "绿色",
        "yellow": "黄色",
        "orange": "橙色",
        "red": "红色",
    }
    return {
        "risk_level": level,
        "risk_label": label_map[level],
        "risk_type": risk_type,
        "signals": signals,
        "actions": actions,
        "baseline": {"litter_count": round(baseline_litter, 1)},
    }
