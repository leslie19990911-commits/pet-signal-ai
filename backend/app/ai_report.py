import json
import os
import urllib.request


def _fallback_daily_report(pet, today, risk):
    lines = [
        f"{pet['name']} 今日异常早筛日报",
        "",
        f"风险等级：{risk['risk_label']}，{risk['risk_type']}",
        "",
        "值得关注的变化：",
    ]
    lines.extend(f"- {signal}" for signal in risk["signals"])
    lines.append("")
    lines.append("建议操作：")
    lines.extend(f"- {action}" for action in risk["actions"])
    lines.append("")
    lines.append("提示：本报告只做异常早筛和记录整理，不能替代宠物医生诊断。")
    return "\n".join(lines)


def _fallback_doctor_report(pet, today, risk):
    return "\n".join(
        [
            "问诊前报告",
            "",
            f"宠物：{pet['name']}，{pet.get('age') or '年龄未填'}，{pet.get('sex') or '性别未填'}，{pet.get('neutered') or '绝育情况未填'}",
            f"既往情况：{pet.get('history') or '未记录明显病史'}",
            f"记录日期：{today.get('record_date')}",
            "",
            "今日主要记录：",
            f"- 进食：{today.get('food')}",
            f"- 饮水：{today.get('water')}",
            f"- 猫砂盆次数：{today.get('litter_count')}",
            f"- 尿团大小：{today.get('urine_size')}",
            f"- 精神状态：{today.get('energy')}",
            f"- 呕吐情况：{today.get('vomit')}",
            "",
            "系统识别的变化：",
            *[f"- {signal}" for signal in risk["signals"]],
            "",
            "建议向医生确认：是否需要尿检、影像检查或进一步线下评估。",
            "说明：本报告由行为记录生成，仅用于辅助沟通，不构成诊断。",
        ]
    )


def _build_prompt(pet, history, today, risk):
    return f"""
你是宠物健康异常早筛助手，不做疾病诊断，不替代宠物医生。
请基于宠物档案、最近记录、今日记录和规则引擎风险结果，输出两段内容：
1. 今日异常早筛日报：给普通养猫人看，语言清楚、保守、可执行。
2. 问诊前报告：给宠物医生看，结构化总结关键变化。

必须遵守：
- 不能直接说宠物患有某种疾病。
- 不能建议自行用药。
- 高风险时建议尽快联系宠物医生或线下就医。
- 明确说明这只是早筛和记录整理。

宠物档案：
{json.dumps(pet, ensure_ascii=False)}

最近记录：
{json.dumps(history, ensure_ascii=False)}

今日记录：
{json.dumps(today, ensure_ascii=False)}

规则引擎结果：
{json.dumps(risk, ensure_ascii=False)}

请用如下格式输出：
【今日异常早筛日报】
...

【问诊前报告】
...
""".strip()


def generate_reports(pet, history, today, risk):
    api_key = os.getenv("PET_SIGNAL_AI_API_KEY", "").strip()
    endpoint = os.getenv("PET_SIGNAL_AI_ENDPOINT", "https://api.deepseek.com/chat/completions").strip()
    model = os.getenv("PET_SIGNAL_AI_MODEL", "deepseek-chat").strip()

    if not api_key:
        return {
            "daily_report": _fallback_daily_report(pet, today, risk),
            "doctor_report": _fallback_doctor_report(pet, today, risk),
            "source": "rule-template",
        }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "你是谨慎、保守的宠物异常行为早筛助手。"},
            {"role": "user", "content": _build_prompt(pet, history, today, risk)},
        ],
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
    except Exception:
        return {
            "daily_report": _fallback_daily_report(pet, today, risk),
            "doctor_report": _fallback_doctor_report(pet, today, risk),
            "source": "rule-template",
        }

    daily_marker = "【今日异常早筛日报】"
    doctor_marker = "【问诊前报告】"
    if doctor_marker in text:
        daily = text.split(doctor_marker, 1)[0].replace(daily_marker, "").strip()
        doctor = text.split(doctor_marker, 1)[1].strip()
    else:
        daily = text.replace(daily_marker, "").strip()
        doctor = _fallback_doctor_report(pet, today, risk)

    return {"daily_report": daily, "doctor_report": doctor, "source": "ai"}
