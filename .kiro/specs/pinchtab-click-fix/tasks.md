# Implementation Plan

- [ ] 1. Write bug condition exploration test
  - **Property 1: Bug Condition** - PinchTab 点击操作无法触发页面跳转
  - **CRITICAL**: This test MUST FAIL on unfixed code - failure confirms the bug exists
  - **DO NOT attempt to fix the test or the code when it fails**
  - **NOTE**: This test encodes the expected behavior - it will validate the fix when it passes after implementation
  - **GOAL**: Surface counterexamples that demonstrate the bug exists
  - **Scoped PBT Approach**: For deterministic bugs, scope the property to the concrete failing case(s) to ensure reproducibility
  - Test that clicking live room links/images with PinchTab click API fails to trigger navigation (URL remains unchanged)
  - Test implementation details from Bug Condition in design: `input.api == "PinchTab click API" AND input.element.role IN ["link", "button", "image", "textbox", "searchbox"] AND NOT (pageURLChanged OR elementStateChanged)`
  - The test assertions should match the Expected Behavior Properties from design: URL should change from `https://live.douyin.com/categorynew/...` to `https://live.douyin.com/[直播间ID]`
  - Run test on UNFIXED code
  - **EXPECTED OUTCOME**: Test FAILS (this is correct - it proves the bug exists)
  - Document counterexamples found to understand root cause (e.g., "Clicked ref e57 (live room link), URL remained unchanged after 5 seconds")
  - Mark task complete when test is written, run, and failure is documented
  - _Requirements: 1.1, 1.2, 1.3, 1.5, 2.1, 2.2_

- [ ] 2. Write preservation property tests (BEFORE implementing fix)
  - **Property 2: Preservation** - 非点击操作行为保持不变
  - **IMPORTANT**: Follow observation-first methodology
  - Observe behavior on UNFIXED code for non-buggy inputs (type, press, navigate, screenshot, snapshot actions)
  - Write property-based tests capturing observed behavior patterns from Preservation Requirements
  - Test that DeepSeek AI element recognition continues to work correctly
  - Test that PinchTab type action (text input) continues to work
  - Test that PinchTab press action (keyboard) continues to work
  - Test that PinchTab navigate action continues to work
  - Test that PinchTab screenshot action continues to work
  - Test that PinchTab snapshot action (Accessibility Tree) continues to work
  - Test that training data collection system continues to record attempts
  - Property-based testing generates many test cases for stronger guarantees
  - Run tests on UNFIXED code
  - **EXPECTED OUTCOME**: Tests PASS (this confirms baseline behavior to preserve)
  - Mark task complete when tests are written, run, and passing on unfixed code
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_

- [x] 3. Fix for PinchTab 点击操作失效

  - [x] 3.1 在 douyin_client.py 中实现智能点击函数 smart_click()
    - 创建多层次点击策略：JavaScript 直接点击 → 滚动后点击 → 获取 href 直接导航 → PinchTab 原生点击
    - 每次点击前记录当前 URL，点击后等待 2-3 秒并检查 URL 是否变化
    - 如果 URL 变化或元素状态变化，返回成功
    - 如果所有方法都失败，记录到训练数据并返回失败
    - _Bug_Condition: isBugCondition(input) where input.api == "PinchTab click API" AND input.element.role IN ["link", "button", "image", "textbox", "searchbox"] AND NOT (pageURLChanged OR elementStateChanged)_
    - _Expected_Behavior: 点击操作应触发页面跳转（URL 从 categorynew 变为直播间 ID）或元素响应（如搜索框激活）_
    - _Preservation: DeepSeek 识别能力、type/press/navigate/screenshot/snapshot 操作、训练数据收集、diagnose.py 工具必须保持不变_
    - _Requirements: 1.1, 1.2, 1.3, 1.5, 2.1, 2.2, 2.3, 2.4, 2.6_

  - [x] 3.2 实现 JavaScript 直接点击方法（方法 1）
    - ✅ 已实现，使用 `/evaluate` 端点执行 JavaScript: `document.querySelector('[ref="..."]').click()`
    - ✅ 检查元素是否存在，如果不存在返回错误
    - ✅ 执行点击后等待 2-3 秒
    - ✅ 验证 URL 是否变化或元素状态是否改变
    - _Bug_Condition: PinchTab click API 无法触发点击事件_
    - _Expected_Behavior: JavaScript 点击应成功触发页面跳转_
    - _Preservation: 其他 PinchTab 操作不受影响_
    - _Requirements: 2.1, 2.2, 2.6_

  - [x] 3.3 实现滚动到元素后点击方法（方法 2）
    - ✅ 已实现，使用 `/evaluate` 端点执行 JavaScript: `element.scrollIntoView({behavior: 'smooth', block: 'center'})`
    - ✅ 等待 500ms 让滚动完成
    - ✅ 执行 `element.click()`
    - ✅ 验证操作是否成功
    - _Bug_Condition: 元素可能不在视口内导致点击失败_
    - _Expected_Behavior: 滚动到元素后点击应成功_
    - _Preservation: 页面滚动不影响其他操作_
    - _Requirements: 2.1, 2.2, 2.6_

  - [x] 3.4 实现获取 href 并直接导航方法（方法 3，仅限链接）
    - ✅ 已实现，使用 `/evaluate` 端点获取元素的 href 属性
    - ✅ 如果 href 存在且有效，使用 navigate action 直接跳转
    - ✅ 这是最可靠的方法，适用于链接元素
    - ✅ 已验证：直接导航到 `https://live.douyin.com/430991945016` 成功
    - _Bug_Condition: PinchTab click API 无法触发链接跳转_
    - _Expected_Behavior: 直接导航到 href 应成功进入直播间_
    - _Preservation: navigate action 已验证正常工作_
    - _Requirements: 2.1, 2.2, 2.6_

  - [x] 3.5 实现实例健康检查和自动恢复机制
    - 创建 ensure_instance_healthy() 方法
    - 在每次操作前检查实例是否能正常响应（GET /instances/{id}/tabs）
    - 如果实例不健康（HTTP 502/503 或超时），自动清理并重新创建
    - 记录实例恢复事件到日志
    - _Bug_Condition: Bridge 进程僵尸化导致实例卡住_
    - _Expected_Behavior: 实例应保持健康状态，能正常响应 API 请求_
    - _Preservation: diagnose.py 工具的清理功能保持不变_
    - _Requirements: 1.4, 2.5_

  - [ ] 3.6 更新 live_browse.py 使用 smart_click()
    - 将所有 `session.post(..., json={"kind": "click", "ref": ref})` 替换为 `smart_click(ref, element_info)`
    - 传递元素信息（name, role）用于日志记录
    - 验证点击成功后再继续后续操作
    - 记录点击成功率到训练数据
    - _Bug_Condition: 当前代码使用 PinchTab click API 导致 0% 成功率_
    - _Expected_Behavior: 使用 smart_click 后成功率应 > 80%_
    - _Preservation: DeepSeek 识别、训练数据收集保持不变_
    - _Requirements: 2.1, 2.2, 2.6_

  - [ ] 3.7 更新 live_search.py 使用 smart_click()
    - 将搜索框和搜索按钮的点击操作替换为 smart_click()
    - 如果搜索按钮点击失败，保留 press Enter 作为备选方案
    - 验证搜索功能完整流程
    - _Bug_Condition: 搜索框和按钮点击失败_
    - _Expected_Behavior: 搜索框应激活，搜索应触发_
    - _Preservation: type 和 press 操作保持不变_
    - _Requirements: 2.3, 2.4, 2.6_

  - [ ] 3.8 Verify bug condition exploration test now passes
    - **Property 1: Expected Behavior** - 点击操作成功触发页面跳转
    - **IMPORTANT**: Re-run the SAME test from task 1 - do NOT write a new test
    - The test from task 1 encodes the expected behavior
    - When this test passes, it confirms the expected behavior is satisfied
    - Run bug condition exploration test from step 1
    - **EXPECTED OUTCOME**: Test PASSES (confirms bug is fixed)
    - Verify that clicking live room links/images now successfully changes URL
    - Verify success rate > 80% for link clicks, > 80% for image clicks
    - _Requirements: 2.1, 2.2, 2.6_

  - [ ] 3.9 Verify preservation tests still pass
    - **Property 2: Preservation** - 非点击操作行为不变
    - **IMPORTANT**: Re-run the SAME tests from task 2 - do NOT write new tests
    - Run preservation property tests from step 2
    - **EXPECTED OUTCOME**: Tests PASS (confirms no regressions)
    - Confirm all tests still pass after fix (no regressions)
    - Verify DeepSeek recognition, type, press, navigate, screenshot, snapshot all work
    - Verify training data collection continues to work
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_

- [ ] 4. Checkpoint - Ensure all tests pass
  - Run complete test suite: bug condition test + preservation tests
  - Verify all tests pass
  - Run integration test: complete live room interaction flow (search → click → enter → send message)
  - Verify success rate > 70% for complete flow
  - If any issues arise, ask the user for guidance
  - Document final success rates and any remaining issues
