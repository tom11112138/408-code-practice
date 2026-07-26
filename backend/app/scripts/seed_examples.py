"""示例题导入脚本

用法：
    python -m app.scripts.seed_examples
"""
from __future__ import annotations

import sys

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.logging import logger, setup_logging
from app.models.chapter import Chapter
from app.models.problem import Difficulty, Problem
from app.models.problem_template import CompilerStandard, Language, ProblemTemplate
from app.models.test_case import TestCase, TestCategory


# ============================================================
# 示例题一：顺序表逆置
# ============================================================

PROBLEM1 = {
    "title": "顺序表逆置",
    "description": (
        "定义一个顺序表类型 Sqlist，编写函数将顺序表 L 中的元素逆置。\n\n"
        "要求：\n- 时间复杂度 O(n)\n- 空间复杂度 O(1)\n"
        "只能使用常数级额外空间。"
    ),
    "source_year": 2024,
    "source_number": 1,
    "difficulty": Difficulty.easy,
    "time_limit_ms": 1000,
    "memory_limit_mb": 256,
}

# C 模板
PROBLEM1_C_HEADER = """#ifndef PROBLEM_H
#define PROBLEM_H

#define MAXSIZE 100

typedef struct {
    int data[MAXSIZE];
    int length;
} Sqlist;

void Reverse(Sqlist *L);

#endif
"""

PROBLEM1_C_STARTER = """void Reverse(Sqlist *L) {
    /* 在这里填写你的代码 */
}
"""

PROBLEM1_C_JUDGE = """#include "problem.h"

#include <stdlib.h>
#include <string.h>

static int test_case_empty(void) {
    Sqlist L = {{0}, 0};
    Reverse(&L);
    return L.length == 0 ? 0 : 1;
}

static int test_case_single(void) {
    Sqlist L = {{7}, 1};
    Reverse(&L);
    return L.data[0] == 7 ? 0 : 1;
}

static int test_case_odd(void) {
    Sqlist L = {{1, 2, 3, 4, 5}, 5};
    Reverse(&L);
    int expected[] = {5, 4, 3, 2, 1};
    for (int i = 0; i < 5; ++i) {
        if (L.data[i] != expected[i]) return 1;
    }
    return 0;
}

static int test_case_even(void) {
    Sqlist L = {{1, 2, 3, 4}, 4};
    Reverse(&L);
    int expected[] = {4, 3, 2, 1};
    for (int i = 0; i < 4; ++i) {
        if (L.data[i] != expected[i]) return 1;
    }
    return 0;
}

static int test_case_duplicate(void) {
    Sqlist L = {{3, 3, 1, 1, 2, 2}, 6};
    Reverse(&L);
    int expected[] = {2, 2, 1, 1, 3, 3};
    for (int i = 0; i < 6; ++i) {
        if (L.data[i] != expected[i]) return 1;
    }
    return 0;
}

static int test_case_large(void) {
    Sqlist L = {{0}};
    L.length = MAXSIZE;
    for (int i = 0; i < MAXSIZE; ++i) L.data[i] = i;
    Reverse(&L);
    for (int i = 0; i < MAXSIZE; ++i) {
        if (L.data[i] != MAXSIZE - 1 - i) return 1;
    }
    return 0;
}

int main(int argc, char *argv[]) {
    if (argc != 2) return 100;
    int case_id = atoi(argv[1]);
    switch (case_id) {
        case 1: return test_case_empty();
        case 2: return test_case_single();
        case 3: return test_case_odd();
        case 4: return test_case_even();
        case 5: return test_case_duplicate();
        case 6: return test_case_large();
        default: return 100;
    }
}
"""

# C++ 模板
PROBLEM1_CPP_HEADER = """#ifndef PROBLEM_HPP
#define PROBLEM_HPP

#define MAXSIZE 100

typedef struct {
    int data[MAXSIZE];
    int length;
} Sqlist;

void Reverse(Sqlist &L);

#endif
"""

PROBLEM1_CPP_STARTER = """void Reverse(Sqlist &L) {
    // 在这里填写你的代码
}
"""

PROBLEM1_CPP_JUDGE = """#include "problem.hpp"

#include <cstdlib>

static bool test_case_empty() {
    Sqlist L = {{}, 0};
    Reverse(L);
    return L.length == 0;
}

static bool test_case_single() {
    Sqlist L = {{7}, 1};
    Reverse(L);
    return L.data[0] == 7;
}

static bool test_case_odd() {
    Sqlist L = {{1, 2, 3, 4, 5}, 5};
    Reverse(L);
    int expected[] = {5, 4, 3, 2, 1};
    for (int i = 0; i < 5; ++i) {
        if (L.data[i] != expected[i]) return false;
    }
    return true;
}

static bool test_case_even() {
    Sqlist L = {{1, 2, 3, 4}, 4};
    Reverse(L);
    int expected[] = {4, 3, 2, 1};
    for (int i = 0; i < 4; ++i) {
        if (L.data[i] != expected[i]) return false;
    }
    return true;
}

static bool test_case_duplicate() {
    Sqlist L = {{3, 3, 1, 1, 2, 2}, 6};
    Reverse(L);
    int expected[] = {2, 2, 1, 1, 3, 3};
    for (int i = 0; i < 6; ++i) {
        if (L.data[i] != expected[i]) return false;
    }
    return true;
}

static bool test_case_large() {
    Sqlist L = {{}, 0};
    L.length = MAXSIZE;
    for (int i = 0; i < MAXSIZE; ++i) L.data[i] = i;
    Reverse(L);
    for (int i = 0; i < MAXSIZE; ++i) {
        if (L.data[i] != MAXSIZE - 1 - i) return false;
    }
    return true;
}

int main(int argc, char* argv[]) {
    if (argc != 2) return 100;
    const int case_id = std::atoi(argv[1]);
    switch (case_id) {
        case 1: return test_case_empty() ? 0 : 1;
        case 2: return test_case_single() ? 0 : 1;
        case 3: return test_case_odd() ? 0 : 1;
        case 4: return test_case_even() ? 0 : 1;
        case 5: return test_case_duplicate() ? 0 : 1;
        case 6: return test_case_large() ? 0 : 1;
        default: return 100;
    }
}
"""

PROBLEM1_TEST_CASES = [
    {"name": "空表", "case_id": 1, "is_public": True, "category": TestCategory.empty},
    {"name": "单元素", "case_id": 2, "is_public": True, "category": TestCategory.single},
    {"name": "奇数长度", "case_id": 3, "is_public": True, "category": TestCategory.normal},
    {"name": "偶数长度", "case_id": 4, "is_public": False, "category": TestCategory.normal},
    {"name": "重复元素", "case_id": 5, "is_public": False, "category": TestCategory.duplicate},
    {"name": "最大长度", "case_id": 6, "is_public": False, "category": TestCategory.boundary},
]


# ============================================================
# 示例题二：删除单链表中所有值为 x 的结点
# ============================================================

PROBLEM2 = {
    "title": "删除单链表中所有值为 x 的结点",
    "description": (
        "带头结点的单链表 L，编写函数删除 L 中所有数据域值为 x 的结点。\n\n"
        "要求：\n- 时间复杂度 O(n)\n- 空间复杂度 O(1)\n"
        "释放被删除结点的内存。"
    ),
    "source_year": 2023,
    "source_number": 2,
    "difficulty": Difficulty.medium,
    "time_limit_ms": 1000,
    "memory_limit_mb": 256,
}

PROBLEM2_C_HEADER = """#ifndef PROBLEM_H
#define PROBLEM_H

#include <stdlib.h>

typedef struct LNode {
    int data;
    struct LNode *next;
} LNode, *LinkList;

void DeleteX(LinkList L, int x);

#endif
"""

PROBLEM2_C_STARTER = """void DeleteX(LinkList L, int x) {
    /* 在这里填写你的代码 */
}
"""

PROBLEM2_C_JUDGE = """#include "problem.h"

#include <stdlib.h>

static LinkList build_list(const int *arr, int n) {
    LinkList head = (LinkList)malloc(sizeof(LNode));
    head->next = NULL;
    LinkList tail = head;
    for (int i = 0; i < n; ++i) {
        LNode *node = (LNode *)malloc(sizeof(LNode));
        node->data = arr[i];
        node->next = NULL;
        tail->next = node;
        tail = node;
    }
    return head;
}

static void free_list(LinkList L) {
    LNode *p = L;
    while (p) {
        LNode *n = p->next;
        free(p);
        p = n;
    }
}

static int list_equal(LinkList L, const int *expected, int n) {
    LNode *p = L->next;
    for (int i = 0; i < n; ++i) {
        if (!p || p->data != expected[i]) return 1;
        p = p->next;
    }
    if (p) return 1;
    return 0;
}

static int test_empty(void) {
    LinkList L = build_list((int[]){0}, 0);
    DeleteX(L, 5);
    int r = (L->next == NULL) ? 0 : 1;
    free_list(L);
    return r;
}

static int test_no_match(void) {
    int arr[] = {1, 2, 3};
    int expected[] = {1, 2, 3};
    LinkList L = build_list(arr, 3);
    DeleteX(L, 9);
    int r = list_equal(L, expected, 3);
    free_list(L);
    return r;
}

static int test_single_match(void) {
    int arr[] = {1, 5, 3};
    int expected[] = {1, 3};
    LinkList L = build_list(arr, 3);
    DeleteX(L, 5);
    int r = list_equal(L, expected, 2);
    free_list(L);
    return r;
}

static int test_consecutive(void) {
    int arr[] = {5, 5, 1, 5, 2};
    int expected[] = {1, 2};
    LinkList L = build_list(arr, 5);
    DeleteX(L, 5);
    int r = list_equal(L, expected, 2);
    free_list(L);
    return r;
}

static int test_all_match(void) {
    int arr[] = {7, 7, 7, 7};
    LinkList L = build_list(arr, 4);
    DeleteX(L, 7);
    int r = (L->next == NULL) ? 0 : 1;
    free_list(L);
    return r;
}

static int test_head_tail(void) {
    int arr[] = {3, 1, 2, 3};
    int expected[] = {1, 2};
    LinkList L = build_list(arr, 4);
    DeleteX(L, 3);
    int r = list_equal(L, expected, 2);
    free_list(L);
    return r;
}

static int test_large(void) {
    int n = 1000;
    int *arr = (int *)malloc(sizeof(int) * n);
    for (int i = 0; i < n; ++i) arr[i] = (i % 2 == 0) ? 9 : i;
    LinkList L = build_list(arr, n);
    DeleteX(L, 9);
    LNode *p = L->next;
    int r = 0;
    for (int i = 0; i < n; ++i) {
        if (i % 2 == 0) continue;
        if (!p || p->data != i) { r = 1; break; }
        p = p->next;
    }
    if (p) r = 1;
    free_list(L);
    free(arr);
    return r;
}

int main(int argc, char *argv[]) {
    if (argc != 2) return 100;
    int case_id = atoi(argv[1]);
    switch (case_id) {
        case 1: return test_empty();
        case 2: return test_no_match();
        case 3: return test_single_match();
        case 4: return test_consecutive();
        case 5: return test_all_match();
        case 6: return test_head_tail();
        case 7: return test_large();
        default: return 100;
    }
}
"""

PROBLEM2_CPP_HEADER = """#ifndef PROBLEM_HPP
#define PROBLEM_HPP

typedef struct LNode {
    int data;
    struct LNode *next;
} LNode, *LinkList;

void DeleteX(LinkList &L, int x);

#endif
"""

PROBLEM2_CPP_STARTER = """void DeleteX(LinkList &L, int x) {
    // 在这里填写你的代码
}
"""

PROBLEM2_CPP_JUDGE = """#include "problem.hpp"

#include <cstdlib>

static LinkList build_list(const int *arr, int n) {
    LinkList head = new LNode;
    head->next = nullptr;
    LinkList tail = head;
    for (int i = 0; i < n; ++i) {
        LNode *node = new LNode;
        node->data = arr[i];
        node->next = nullptr;
        tail->next = node;
        tail = node;
    }
    return head;
}

static void free_list(LinkList L) {
    LNode *p = L;
    while (p) {
        LNode *n = p->next;
        delete p;
        p = n;
    }
}

static bool list_equal(LinkList L, const int *expected, int n) {
    LNode *p = L->next;
    for (int i = 0; i < n; ++i) {
        if (!p || p->data != expected[i]) return false;
        p = p->next;
    }
    return p == nullptr;
}

static bool test_empty() {
    int arr[] = {0};
    LinkList L = build_list(arr, 0);
    DeleteX(L, 5);
    bool ok = L->next == nullptr;
    free_list(L);
    return ok;
}

static bool test_no_match() {
    int arr[] = {1, 2, 3};
    int expected[] = {1, 2, 3};
    LinkList L = build_list(arr, 3);
    DeleteX(L, 9);
    bool ok = list_equal(L, expected, 3);
    free_list(L);
    return ok;
}

static bool test_single_match() {
    int arr[] = {1, 5, 3};
    int expected[] = {1, 3};
    LinkList L = build_list(arr, 3);
    DeleteX(L, 5);
    bool ok = list_equal(L, expected, 2);
    free_list(L);
    return ok;
}

static bool test_consecutive() {
    int arr[] = {5, 5, 1, 5, 2};
    int expected[] = {1, 2};
    LinkList L = build_list(arr, 5);
    DeleteX(L, 5);
    bool ok = list_equal(L, expected, 2);
    free_list(L);
    return ok;
}

static bool test_all_match() {
    int arr[] = {7, 7, 7, 7};
    LinkList L = build_list(arr, 4);
    DeleteX(L, 7);
    bool ok = L->next == nullptr;
    free_list(L);
    return ok;
}

static bool test_head_tail() {
    int arr[] = {3, 1, 2, 3};
    int expected[] = {1, 2};
    LinkList L = build_list(arr, 4);
    DeleteX(L, 3);
    bool ok = list_equal(L, expected, 2);
    free_list(L);
    return ok;
}

static bool test_large() {
    const int n = 1000;
    int *arr = new int[n];
    for (int i = 0; i < n; ++i) arr[i] = (i % 2 == 0) ? 9 : i;
    LinkList L = build_list(arr, n);
    DeleteX(L, 9);
    LNode *p = L->next;
    bool ok = true;
    for (int i = 0; i < n; ++i) {
        if (i % 2 == 0) continue;
        if (!p || p->data != i) { ok = false; break; }
        p = p->next;
    }
    if (p) ok = false;
    free_list(L);
    delete[] arr;
    return ok;
}

int main(int argc, char* argv[]) {
    if (argc != 2) return 100;
    const int case_id = std::atoi(argv[1]);
    switch (case_id) {
        case 1: return test_empty() ? 0 : 1;
        case 2: return test_no_match() ? 0 : 1;
        case 3: return test_single_match() ? 0 : 1;
        case 4: return test_consecutive() ? 0 : 1;
        case 5: return test_all_match() ? 0 : 1;
        case 6: return test_head_tail() ? 0 : 1;
        case 7: return test_large() ? 0 : 1;
        default: return 100;
    }
}
"""

PROBLEM2_TEST_CASES = [
    {"name": "空链表", "case_id": 1, "is_public": True, "category": TestCategory.empty},
    {"name": "无匹配结点", "case_id": 2, "is_public": True, "category": TestCategory.normal},
    {"name": "单个匹配", "case_id": 3, "is_public": True, "category": TestCategory.single},
    {"name": "连续多个匹配", "case_id": 4, "is_public": False, "category": TestCategory.duplicate},
    {"name": "全部匹配", "case_id": 5, "is_public": False, "category": TestCategory.special},
    {"name": "头部和尾部匹配", "case_id": 6, "is_public": False, "category": TestCategory.boundary},
    {"name": "大规模链表", "case_id": 7, "is_public": False, "category": TestCategory.large},
]


def _create_problem_with_templates(db, chapter_map: dict[str, int]) -> None:
    # 示例题一
    p1 = db.scalar(select(Problem).where(Problem.title == PROBLEM1["title"]))
    if p1 is None:
        p1 = Problem(
            **PROBLEM1,
            chapter_id=chapter_map.get("线性表"),
            enabled=True,
        )
        db.add(p1)
        db.flush()
        logger.info("seeded problem1 id=%s", p1.id)

        c_tpl = ProblemTemplate(
            problem_id=p1.id,
            language=Language.c,
            public_header_code=PROBLEM1_C_HEADER,
            internal_header_code="",
            function_declaration="void Reverse(Sqlist *L);",
            starter_code=PROBLEM1_C_STARTER,
            judge_code=PROBLEM1_C_JUDGE,
            compiler_standard=CompilerStandard.c11,
            enabled=True,
        )
        db.add(c_tpl)
        db.flush()
        for idx, tc in enumerate(PROBLEM1_TEST_CASES):
            db.add(TestCase(
                problem_template_id=c_tpl.id,
                name=tc["name"],
                case_id=tc["case_id"],
                is_public=tc["is_public"],
                category=tc["category"],
                score=10,
                sort_order=idx,
                enabled=True,
            ))

        cpp_tpl = ProblemTemplate(
            problem_id=p1.id,
            language=Language.cpp,
            public_header_code=PROBLEM1_CPP_HEADER,
            internal_header_code="",
            function_declaration="void Reverse(Sqlist &L);",
            starter_code=PROBLEM1_CPP_STARTER,
            judge_code=PROBLEM1_CPP_JUDGE,
            compiler_standard=CompilerStandard.cpp17,
            enabled=True,
        )
        db.add(cpp_tpl)
        db.flush()
        for idx, tc in enumerate(PROBLEM1_TEST_CASES):
            db.add(TestCase(
                problem_template_id=cpp_tpl.id,
                name=tc["name"],
                case_id=tc["case_id"],
                is_public=tc["is_public"],
                category=tc["category"],
                score=10,
                sort_order=idx,
                enabled=True,
            ))

    # 示例题二
    p2 = db.scalar(select(Problem).where(Problem.title == PROBLEM2["title"]))
    if p2 is None:
        p2 = Problem(
            **PROBLEM2,
            chapter_id=chapter_map.get("线性表"),
            enabled=True,
        )
        db.add(p2)
        db.flush()
        logger.info("seeded problem2 id=%s", p2.id)

        c_tpl2 = ProblemTemplate(
            problem_id=p2.id,
            language=Language.c,
            public_header_code=PROBLEM2_C_HEADER,
            internal_header_code="",
            function_declaration="void DeleteX(LinkList L, int x);",
            starter_code=PROBLEM2_C_STARTER,
            judge_code=PROBLEM2_C_JUDGE,
            compiler_standard=CompilerStandard.c11,
            enabled=True,
        )
        db.add(c_tpl2)
        db.flush()
        for idx, tc in enumerate(PROBLEM2_TEST_CASES):
            db.add(TestCase(
                problem_template_id=c_tpl2.id,
                name=tc["name"],
                case_id=tc["case_id"],
                is_public=tc["is_public"],
                category=tc["category"],
                score=10,
                sort_order=idx,
                enabled=True,
            ))

        cpp_tpl2 = ProblemTemplate(
            problem_id=p2.id,
            language=Language.cpp,
            public_header_code=PROBLEM2_CPP_HEADER,
            internal_header_code="",
            function_declaration="void DeleteX(LinkList &L, int x);",
            starter_code=PROBLEM2_CPP_STARTER,
            judge_code=PROBLEM2_CPP_JUDGE,
            compiler_standard=CompilerStandard.cpp17,
            enabled=True,
        )
        db.add(cpp_tpl2)
        db.flush()
        for idx, tc in enumerate(PROBLEM2_TEST_CASES):
            db.add(TestCase(
                problem_template_id=cpp_tpl2.id,
                name=tc["name"],
                case_id=tc["case_id"],
                is_public=tc["is_public"],
                category=tc["category"],
                score=10,
                sort_order=idx,
                enabled=True,
            ))


def main() -> None:
    setup_logging()
    with SessionLocal() as db:
        chapters = list(db.scalars(select(Chapter).order_by(Chapter.sort_order)))
        chapter_map = {ch.name: ch.id for ch in chapters}
        _create_problem_with_templates(db, chapter_map)
        db.commit()
    print("示例题导入完成")
    logger.info("examples seeded")


if __name__ == "__main__":
    main()
