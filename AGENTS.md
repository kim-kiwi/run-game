한글 파일 안깨지게 다뤄줘.
파일들은 UTF-8 형식을 사용해줘.
git 관련 작업은 하지마. 대신 git.md에 어떻게 하면 좋을지 적어둬.

장애물의 do_spawn은 호출 즉시 해당 장애물을 소환한다는 뜻이야. 장애물 소환 로직을 호출하는게 아니야!
force_spawn은 레거시야. 만들지마. 사용하지 않아.
can_spawn_at 또한 레거시야. 만들지마. 사용하지 않아.

Before making any code changes, perform a complete analysis of the entire source codebase and document the results in `system.md`.

The analysis must include:

* Overall architecture
* Module and dependency relationships
* Runtime execution flow
* Actual user interaction flow
* Internal system flow
* Data flow between components
* Key entry points and responsibilities of each module

After the analysis is completed:

1. Create a detailed implementation plan.
2. Write the plan as one or more markdown files under `tasks/`.
3. Break the work into clear, sequential steps.
4. Describe the purpose, scope, and expected outcome of each step.

Implementation requirements:

* Business logic must be separated into dedicated `*_logic.py` modules.
* Avoid placing business logic directly in route handlers, controllers, or UI layers.
* Follow existing project conventions unless there is a strong reason to improve them.

Do not begin implementation until:

* `system.md` has been created and completed.
* The corresponding `tasks/*.md` files have been created and completed.

Required workflow:

1. Analyze source code.
2. Create `system.md`.
3. Create `tasks/*.md`.
4. Review the plan for completeness.
5. Only then start implementation.
