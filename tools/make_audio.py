"""生成 audio/ 里的朗读录音。需要 edge-tts。用法：python3 tools/make_audio.py（已有的文件会跳过）"""
import asyncio, pathlib, edge_tts
OUT = pathlib.Path(__file__).resolve().parent.parent / "audio"
VOICE = "zh-CN-XiaoyiNeural"
C = "零一二三四五六七八九"
def cn(n):
    if n < 10: return C[n]
    t = "" if 10 < n < 20 else C[n // 10]
    return t + "十" + (C[n % 10] if n % 10 else "")
# "得"单独念会变成轻声 de，用同音字"德"让它读 dé
clips = {"end": "太棒啦，今天完成了！", "hatch": "哇，新的小动物孵出来啦！"}
for i, n in enumerate("小猫头鹰 橘子小猫 蝴蝶结小兔 垂耳小狗 熊猫宝宝 小狐狸 小海豚 六角恐龙 小萌龙 花蝴蝶 月亮树懒 独角兽 滑板小黄鸭".split()):
    clips[f"gift-{i}"] = f"恭喜过关！送给你一只{n}！"
for a in range(1, 10):
    for b in range(1, 10):
        p = a * b
        clips[f"m-{a}-{b}"] = f"{C[a]}乘{C[b]}，等于几？"
        clips[f"w-{a}-{b}"] = f"{C[a]}乘几，等于{cn(p)}？"
        if a <= b:
            clips[f"f-{a}-{b}"] = f"{C[a]}{C[b]}德{cn(p)}。" if p < 10 else f"{C[a]}{C[b]}，{cn(p)}。"
            clips[f"h-{a}-{b}"] = f"{C[a]}{C[b]}德？" if p < 10 else f"{C[a]}{C[b]}？"
async def main():
    sem = asyncio.Semaphore(8)
    async def one(k, t):
        f = OUT / f"{k}.mp3"
        if f.exists() and f.stat().st_size > 2000: return
        async with sem:
            for i in range(4):
                try:
                    await edge_tts.Communicate(t, VOICE, rate="-8%").save(str(f)); return
                except Exception as e:
                    f.unlink(missing_ok=True); err = e; await asyncio.sleep(1 + i)
            print("失败", k, err)
    await asyncio.gather(*(one(k, t) for k, t in clips.items()))
    print(len(clips), "句，已有", len(list(OUT.glob("*.mp3"))))
asyncio.run(main())
