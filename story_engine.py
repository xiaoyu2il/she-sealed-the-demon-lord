#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《她亲手封印的魔尊》互动漫剧剧本引擎
====================================

一个零依赖的 Python 小项目，把一支古风仙侠虐恋漫剧做成
可以在终端里玩的分支剧情：

* 按集播放剧本（每集 6 场，对应 6 段 10 秒漫剧镜头）
* 在关键节点替沈清瑶做选择，选择会影响「信任」与「魔气」数值
* 数值会导向不同的结局（同归于尽 / 再次封印 / 带他回家）
* 一键把任意一集导出成 Markdown 分镜剧本，方便继续做漫剧

用法
----
    python3 story_engine.py              # 互动模式，从第一集开始玩
    python3 story_engine.py --list       # 列出所有集数与场次
    python3 story_engine.py --episode 2  # 只看第二集剧本
    python3 story_engine.py --export 1   # 导出第一集分镜到 stdout
    python3 story_engine.py --auto       # 自动播放（含默认选择），适合演示
"""

from __future__ import annotations

import argparse
import random
import sys
import textwrap
from dataclasses import dataclass, field


@dataclass
class Choice:
    """一个分支选项：文字 + 对数值的影响 + 选完之后的一句回响。"""

    text: str
    trust_delta: int = 0
    demonic_delta: int = 0
    echo: str = ""


@dataclass
class Scene:
    """一场戏：对应漫剧里一段约 10 秒的镜头。"""

    title: str
    location: str
    narration: str
    lines: list = field(default_factory=list)
    choices: list = field(default_factory=list)
    camera: str = ""


@dataclass
class Episode:
    number: int
    title: str
    logline: str
    scenes: list = field(default_factory=list)

    @property
    def runtime_seconds(self) -> int:
        return len(self.scenes) * 10


@dataclass
class GameState:
    trust: int = 50
    demonic: int = 30
    memories: list = field(default_factory=list)

    def apply(self, choice: Choice) -> None:
        self.trust = max(0, min(100, self.trust + choice.trust_delta))
        self.demonic = max(0, min(100, self.demonic + choice.demonic_delta))

    def ending(self):
        if self.demonic >= 85:
            return (
                "结局 · 魔渊同坠",
                "魔气彻底吞没了他的理智。沈清瑶抱住他，一同坠入魔渊。"
                "三百年后，封魔台上只剩一柄断剑，和年年盛开的桃花。",
            )
        if self.trust >= 75 and self.demonic <= 55:
            return (
                "结局 · 带他回家",
                "她以仙骨为引，一点点化去他体内的魔气。"
                "天亮时，他睁开眼，第一句话是：「清瑶，这次换我等你三百年。」",
            )
        return (
            "结局 · 再次封印",
            "为了苍生，她再次亲手把封印打入他心口。"
            "他笑着闭上眼：「没关系，我等你。下一次，别让我等太久。」",
        )


CHARACTERS = {
    "沈清瑶": {
        "身份": "仙门首座",
        "造型": "乌黑长发半束，眉心一点朱砂，月白与浅青色广袖仙裙，银色长剑",
        "性格": "清冷克制，认定的事九头牛拉不回；对苍生负责，对顾长渊愧疚",
        "秘密": "三百年前亲手封印顾长渊的人，正是她自己——而她忘了。",
    },
    "顾长渊": {
        "身份": "被封印三百年的魔尊",
        "造型": "黑色长发，玄黑与暗红长袍，苍白俊美，眼角一道浅疤",
        "性格": "温柔隐忍，嘴上不饶人，心里只装得下一个人",
        "秘密": "当年自愿受封，还亲手抹去了她的记忆，只为让她活下去。",
    },
    "玄衡长老": {
        "身份": "仙门长老，幕后黑手",
        "造型": "灰白长须，深灰道袍，拂尘不离手",
        "性格": "道貌岸然，野心勃勃",
        "秘密": "三百年前真正打开魔渊、嫁祸顾长渊的人，是他。",
    },
}

EPISODES = [
    Episode(
        number=1,
        title="她亲手封印的魔尊",
        logline="仙门首座奉命斩魔，却在最后一剑时想起：亲手封印他的人，是她自己。",
        scenes=[
            Scene(
                title="雪夜破封",
                location="封魔台 · 雪夜",
                narration="锁链寸寸崩断，被封印三百年的魔尊，从风雪里走出来。",
                lines=[
                    ("沈清瑶", "魔尊顾长渊，今日我来取你性命。"),
                    ("顾长渊", "三百年了，你还是先拿剑指着我。"),
                ],
                camera="大全景推近，雪花与锁链碎片同框，剑尖特写。",
                choices=[
                    Choice("剑尖再进一寸", trust_delta=-10, demonic_delta=5,
                           echo="他垂眸看着剑尖，像是早已习惯了疼。"),
                    Choice("莫名心口一痛，剑势稍缓", trust_delta=10,
                           echo="她说不清为什么，这一剑，竟有些刺不下去。"),
                ],
            ),
            Scene(
                title="桃花挡雷",
                location="三百年前 · 桃花树下（闪回）",
                narration="记忆的碎片：天雷劈下，他毫不犹豫地挡在她身前。",
                lines=[
                    ("沈清瑶", "长渊，别死！"),
                    ("顾长渊", "只要你活着，我做什么都愿意。"),
                ],
                camera="暖色调闪回，花瓣慢镜头，与雪夜冷色形成对照。",
            ),
            Scene(
                title="刺肩不躲",
                location="封魔台",
                narration="长老在远处厉声催促，她的剑刺入他肩头，他纹丝不动。",
                lines=[
                    ("玄衡长老", "清瑶，杀了他！"),
                    ("顾长渊", "这一剑，是你欠我的，还是我欠你的？"),
                ],
                camera="肩头血花绽开的特写，切她颤抖的手。",
                choices=[
                    Choice("拔剑后退", trust_delta=5,
                           echo="血顺着剑刃滴在雪上，像一朵朵红梅。"),
                    Choice("追问他什么意思", trust_delta=10, demonic_delta=-5,
                           echo="他望着她，眼底有什么东西，碎了。"),
                ],
            ),
            Scene(
                title="亲手封印",
                location="三百年前 · 魔渊之畔（闪回）",
                narration="苍生大劫，她含泪把封印打入他心口，他却握住她的手，替她完成。",
                lines=[
                    ("沈清瑶", "对不起，只有你能镇住魔渊。"),
                    ("顾长渊", "别哭，我等你想起我。"),
                ],
                camera="双手交叠的特写，封印金光漫过画面。",
            ),
            Scene(
                title="相认",
                location="封魔台",
                narration="长剑坠地。她颤抖着抱住重伤的他。",
                lines=[
                    ("沈清瑶", "我想起来了……是我负了你。"),
                    ("顾长渊", "不怪你。只是这一次，别再丢下我。"),
                ],
                camera="环绕镜头，雪与桃花瓣交织飘落。",
            ),
            Scene(
                title="结界护他",
                location="封魔台",
                narration="天雷滚滚，仙门众人逼近。她转身张开结界，护在他身前。",
                lines=[("沈清瑶", "谁敢伤他，先过我这一关！")],
                camera="拉远定格，字幕：未完待续。",
            ),
        ],
    ),
    Episode(
        number=2,
        title="原来我恨错了三百年",
        logline="长老的真面目揭开，他为护她再挡魔气，却在失控边缘掐住了她的脖子。",
        scenes=[
            Scene(
                title="结界护魔",
                location="封魔台 · 雪夜",
                narration="长老带弟子围攻，结界在剑光中摇摇欲坠。",
                lines=[
                    ("玄衡长老", "沈清瑶，你竟敢护魔！"),
                    ("沈清瑶", "三百年前是我封的他。今日，谁也别想再伤他！"),
                ],
                camera="结界裂纹特写，内外对峙的正反打。",
            ),
            Scene(
                title="嫁祸",
                location="封魔台",
                narration="长老冷笑，把三百年前的罪名，一件件扣回他头上。",
                lines=[
                    ("玄衡长老", "当年魔渊暴动，是他想吞了整个仙门！"),
                    ("顾长渊", "清瑶，别听他的……"),
                ],
                camera="她回头看他的眼神特写，动摇一闪而过。",
                choices=[
                    Choice("相信长老的话", trust_delta=-20, demonic_delta=10,
                           echo="他咳出一口血，笑得比哭还难看。"),
                    Choice("相信自己的记忆", trust_delta=20, demonic_delta=-5,
                           echo="她握紧了剑——这一次，剑尖对着长老。"),
                ],
            ),
            Scene(
                title="真相",
                location="三百年前 · 魔渊（闪回）",
                narration="真正打开魔渊的是长老。他自愿受封，还抹去了她的记忆。",
                lines=[("顾长渊", "忘了我，你才能活下去。")],
                camera="黑气从长老袖中涌出的揭示镜头，色调骤冷。",
            ),
            Scene(
                title="以身挡气",
                location="封魔台",
                narration="长老引动魔渊黑气扑向她，他推开她，以身体挡下。",
                lines=[("沈清瑶", "原来我恨错了三百年！")],
                camera="魔纹爬满他脖颈的延时特写。",
            ),
            Scene(
                title="带你回家",
                location="封魔台",
                narration="他双目变红，死死抓住自己的手，不让它伤她。",
                lines=[
                    ("顾长渊", "清瑶……离我远点……我怕我会伤了你。"),
                    ("沈清瑶", "这一次，换我带你回家。"),
                ],
                camera="两人相拥的近景，红瞳与泪光同框。",
                choices=[
                    Choice("抱紧他，用仙力压制魔气", trust_delta=15, demonic_delta=-15,
                           echo="金色的仙力顺着她的掌心，一寸寸渡过去。"),
                    Choice("被魔气震退", demonic_delta=20,
                           echo="黑气冲天而起，他的理智在崩塌边缘。"),
                ],
            ),
            Scene(
                title="掐颈落泪",
                location="封魔台",
                narration="她吻向他眉心，金红光芒爆发。他猛地睁眼，一把掐住她的脖子——下一秒，落下一滴泪。",
                lines=[],
                camera="极近特写定格，字幕：未完待续。",
            ),
        ],
    ),
]


def wrap(text: str, width: int = 62) -> str:
    return "\n".join(textwrap.wrap(text, width=width)) or text


def print_scene(ep: Episode, index: int, scene: Scene) -> None:
    print(f"\n【第{ep.number}集 · 第{index}场】{scene.title}（{scene.location}）")
    print(wrap(scene.narration))
    for speaker, line in scene.lines:
        print(f"  {speaker}：「{line}」")
    if scene.camera:
        print(f"  〔镜头〕{scene.camera}")


def play(state: GameState, auto: bool = False) -> GameState:
    for ep in EPISODES:
        print(f"\n{'=' * 64}\n第{ep.number}集《{ep.title}》约{ep.runtime_seconds}秒\n{ep.logline}\n{'=' * 64}")
        for i, scene in enumerate(ep.scenes, start=1):
            print_scene(ep, i, scene)
            if not scene.choices:
                continue
            for n, choice in enumerate(scene.choices, start=1):
                print(f"    {n}. {choice.text}")
            if auto:
                picked = scene.choices[0]
                print(f"  → 自动选择：{picked.text}")
            else:
                raw = input("  你的选择（回车默认选 1）：").strip()
                if raw.isdigit() and 1 <= int(raw) <= len(scene.choices):
                    picked = scene.choices[int(raw) - 1]
                else:
                    picked = scene.choices[0]
            state.apply(picked)
            if picked.echo:
                print(wrap(picked.echo))
            print(f"  〔信任 {state.trust} · 魔气 {state.demonic}〕")
    title, body = state.ending()
    print(f"\n{'=' * 64}\n{title}\n{wrap(body)}")
    return state


def export_episode(ep: Episode) -> str:
    out = [f"# 第{ep.number}集《{ep.title}》", "", f"> {ep.logline}", "",
           f"预计时长：约 {ep.runtime_seconds} 秒（{len(ep.scenes)} 场 × 10 秒）", ""]
    for i, scene in enumerate(ep.scenes, start=1):
        out += [f"## 第{i}场 · {scene.title}", "", f"- **场景**：{scene.location}",
                f"- **旁白**：{scene.narration}"]
        for speaker, line in scene.lines:
            out.append(f"- **{speaker}**：「{line}」")
        if scene.camera:
            out.append(f"- **镜头**：{scene.camera}")
        if scene.choices:
            out.append("- **分支**：" + " / ".join(c.text for c in scene.choices))
        out.append("")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="《她亲手封印的魔尊》互动漫剧剧本引擎")
    parser.add_argument("--list", action="store_true", help="列出所有集数与场次")
    parser.add_argument("--episode", type=int, help="只看某一集剧本")
    parser.add_argument("--export", type=int, help="导出某一集的 Markdown 分镜")
    parser.add_argument("--auto", action="store_true", help="自动播放（默认选择）")
    parser.add_argument("--characters", action="store_true", help="打印人物档案")
    args = parser.parse_args(argv)

    if args.characters:
        for name, info in CHARACTERS.items():
            print(f"\n{name}")
            for key, value in info.items():
                print(f"  {key}：{value}")
        return 0

    if args.list:
        for ep in EPISODES:
            print(f"第{ep.number}集《{ep.title}》约{ep.runtime_seconds}秒 —— {ep.logline}")
            for i, scene in enumerate(ep.scenes, start=1):
                print(f"  第{i}场 {scene.title}（{scene.location}）")
        return 0

    if args.episode or args.export:
        number = args.episode or args.export
        ep = next((e for e in EPISODES if e.number == number), None)
        if ep is None:
            print(f"没有第{number}集，目前共 {len(EPISODES)} 集。", file=sys.stderr)
            return 1
        if args.export:
            print(export_episode(ep))
        else:
            for i, scene in enumerate(ep.scenes, start=1):
                print_scene(ep, i, scene)
        return 0

    play(GameState(), auto=args.auto)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
