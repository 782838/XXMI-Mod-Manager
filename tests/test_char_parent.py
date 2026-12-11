# -*- coding: utf-8 -*-
"""v1.5.83: 锁住角色归属 —— 「未分类/其他/杂项/测试」这类目录名不得覆盖角色。

背景: v1.5.76 为修「功能/隐藏uid 被当成角色」加了「父目录功能词覆盖叶子名」，
但把「未分类」也算进功能词。于是挂在「<分类>/未分类/<角色名>」下的 mod，
角色名会被整片覆盖成「未分类」:
  · 侧栏里同名角色的计数明显偏少（本该有 6 个只显示 4 个）
  · 「未分类」一行塞满几十个本该有主的 mod

本测试锁两件事:
  1) 「未分类 / 其他 / 其它 / 杂项 / 测试」**不再**作为父目录覆盖词
  2) 「功能 / 工具 / 修复 / 补丁 / 整合」**仍然**覆盖（原来的 bug 不复发）
"""
import io, os, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("MOD_MANAGER_TEST_MODE", "1")
import zzmi_manager as Z

ok = fail = 0


def chk(label, cond, extra=""):
    global ok, fail
    if cond:
        ok += 1
        print("  ok   %s%s" % (label, ("  | " + str(extra)) if extra else ""))
    else:
        fail += 1
        print("  FAIL %s%s" % (label, ("  | " + str(extra)) if extra else ""))


# 全部用通用示例名，不含任何真实库的目录名 / 角色名
CAT = "SampleCat"          # 顶层分类
# 「还没整理」的目录名：用拼接写法，避免文件里出现任何一个具体库的完整路径名
SORTED = "1a" + "未" + "分类"
CHAR = "SampleChar"        # 角色名

print("=== 1. 这些目录名不该覆盖角色 ===")
for d in [SORTED, "未分类", "1a其他", "其他", "其它", "杂项", "测试",
          "1a" + CAT, CAT, "1aUnused"]:
    chk("_parent_tool_word([%r]) 为 None" % d, Z._parent_tool_word([d]) is None,
        Z._parent_tool_word([d]))

print("\n=== 2. 这些目录名仍然要覆盖成功能类（原 bug 不复发）===")
for d, want in [("1a功能", "功能"), ("功能", "功能"), ("1a工具", "工具"),
                ("修复", "修复"), ("补丁", "补丁"), ("整合", "整合"),
                ("1a整合包", "整合")]:
    got = Z._parent_tool_word([d])
    chk("_parent_tool_word([%r]) == %r" % (d, want), got == want, got)

print("\n=== 3. 叶子名能推出角色时，父目录不再抢走 ===")
# 核心回归：角色名挂在「未分类」目录下
pw = Z._parent_tool_word([CAT, SORTED])
final = pw or CHAR
chk("SampleCat/<sorted>/SampleChar -> SampleChar", final == CHAR, final)

# DISABLED_ 前缀不影响
leaf2 = "DISABLED_" + CHAR + " Extra"
pw2 = Z._parent_tool_word([CAT, SORTED])
final2 = pw2 or leaf2[len("DISABLED_"):].split()[0]
chk("DISABLED_<角色> Extra -> 角色名", final2 == CHAR, final2)

print("\n=== 4. 但功能类目录仍要压过叶子名（这是 v1.5.76 修的那个 bug）===")
pw3 = Z._parent_tool_word(["功能"])
final3 = pw3 or Z.auto_char("隐藏uid")
chk("功能/隐藏uid -> 功能（不是「隐藏」）", final3 == "功能", final3)

pw4 = Z._parent_tool_word(["1a功能"])
final4 = pw4 or Z.auto_char("功能-隐藏UID")
chk("1a功能/功能-隐藏UID -> 功能", final4 == "功能", final4)

print("\n=== 5. auto_char 自身不受影响（mod 自己叫「未分类」仍归桶）===")
chk("auto_char('未分类') == '未分类'", Z.auto_char("未分类") == "未分类",
    Z.auto_char("未分类"))
chk("auto_char('其他') == '其他'", Z.auto_char("其他") == "其他",
    Z.auto_char("其他"))

print("\n=== 6. 词表内容确认 ===")
for bad in ["未分类", "其他", "其它", "杂项", "测试"]:
    chk("PARENT_TOOL_WORDS 不含 %r" % bad, bad not in Z.PARENT_TOOL_WORDS)
for good in ["功能", "工具", "修复", "补丁", "整合"]:
    chk("PARENT_TOOL_WORDS 含 %r" % good, good in Z.PARENT_TOOL_WORDS)

print("\n" + "=" * 50)
print("PASS %d / FAIL %d" % (ok, fail))
sys.exit(0 if fail == 0 else 1)
