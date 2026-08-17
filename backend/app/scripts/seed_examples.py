"""导入两个带标准答案的 AI 评审示例题。"""
from __future__ import annotations

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.chapter import Chapter
from app.models.problem import Difficulty, Problem
from app.models.problem_template import CompilerStandard, Language, ProblemTemplate


EXAMPLES = [
    {
        "problem": {
            "title": "顺序表逆置",
            "description": "定义顺序表 Sqlist，将其中元素原地逆置。要求时间复杂度 O(n)，空间复杂度 O(1)。",
            "difficulty": Difficulty.easy,
        },
        "function": {"c": "void Reverse(Sqlist *L);", "cpp": "void Reverse(Sqlist &L);"},
        "starter": {
            "c": "void Reverse(Sqlist *L) {\n    /* 在这里填写你的代码 */\n}",
            "cpp": "void Reverse(Sqlist &L) {\n    // 在这里填写你的代码\n}",
        },
        "solution": {
            "c": "void Reverse(Sqlist *L) { for (int i=0,j=L->length-1;i<j;++i,--j) { int t=L->data[i]; L->data[i]=L->data[j]; L->data[j]=t; } }",
            "cpp": "void Reverse(Sqlist &L) { for (int i=0,j=L.length-1;i<j;++i,--j) { int t=L.data[i]; L.data[i]=L.data[j]; L.data[j]=t; } }",
        },
        "criteria": "必须原地逆置，不得申请与顺序表长度相关的额外空间。",
    },
    {
        "problem": {
            "title": "删除单链表中所有值为 x 的结点",
            "description": "带头结点的单链表 L，删除所有数据域值为 x 的结点并释放内存。要求时间 O(n)、空间 O(1)。",
            "difficulty": Difficulty.medium,
        },
        "function": {"c": "void DeleteX(LinkList L, int x);", "cpp": "void DeleteX(LinkList &L, int x);"},
        "starter": {
            "c": "void DeleteX(LinkList L, int x) {\n    /* 在这里填写你的代码 */\n}",
            "cpp": "void DeleteX(LinkList &L, int x) {\n    // 在这里填写你的代码\n}",
        },
        "solution": {
            "c": "void DeleteX(LinkList L,int x){LNode *p=L,*q=L->next;while(q){if(q->data==x){p->next=q->next;free(q);q=p->next;}else{p=q;q=q->next;}}}",
            "cpp": "void DeleteX(LinkList &L,int x){LNode *p=L,*q=L->next;while(q){if(q->data==x){p->next=q->next;delete q;q=p->next;}else{p=q;q=q->next;}}}",
        },
        "criteria": "必须删除全部匹配结点，并正确释放被删除结点的内存。",
    },
]


def main() -> None:
    with SessionLocal() as db:
        chapter = db.scalar(select(Chapter).where(Chapter.name == "线性表"))
        for example in EXAMPLES:
            title = example["problem"]["title"]
            if db.scalar(select(Problem).where(Problem.title == title)):
                continue
            problem = Problem(
                **example["problem"], chapter_id=chapter.id if chapter else None, enabled=True
            )
            db.add(problem)
            db.flush()
            for language in (Language.c, Language.cpp):
                value = language.value
                db.add(
                    ProblemTemplate(
                        problem_id=problem.id,
                        language=language,
                        function_declaration=example["function"][value],
                        starter_code=example["starter"][value],
                        reference_solution=example["solution"][value],
                        optimal_time_complexity="O(n)",
                        optimal_space_complexity="O(1)",
                        evaluation_criteria=example["criteria"],
                        compiler_standard=(
                            CompilerStandard.c11 if language == Language.c else CompilerStandard.cpp17
                        ),
                        enabled=True,
                    )
                )
        db.commit()
    print("AI 评审示例题导入完成")


if __name__ == "__main__":
    main()
