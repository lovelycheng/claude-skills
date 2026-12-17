---
name: improve-java-ut-coverage
description: 需要提升Java单元测试用例的覆盖率时使用此Skill。用户在提供测试文件和被测方法后，本技能将生成覆盖率提升的任务规划，先根据测试文件获取覆盖率详情，再分析语句未覆盖的原因，最终针对性提供详细的覆盖率提升建议。
allowed-tools: Read, Glob, Grep, CoverageAnalysis
metadata:
  language: java
---

# Skill: improve-java-ut-coverage

当用户提供测试文件和被测方法签名后，先制定覆盖率提升的任务规划，再按照顺序执行以下步骤。

## 执行步骤

### Step 1: 覆盖率数据获取

1. 使用`Read`工具，传入测试文件路径，读取测试文件代码
2. 使用`CoverageAnalysis`工具，传入测试文件路径和被测方法签名，获取返回的覆盖率数据

### Step 2: 覆盖率不足根因分析

根据Step 1获取的测试文件代码和覆盖率数据详情，对每条未覆盖语句进行以下分析：

1. **语句分类**

将未覆盖语句归类为以下类型之一：
- **NULL_CHECK**: 空值检查分支
- **EXCEPTION_HANDLING**: 异常抛出或捕获路径
- **BOUNDARY_CONDITION**: 边界条件判断
- **SWITCH_CASE**: switch语句的特定case分支
- **LOOP_CONDITION**: 循环边界条件（未进入循环/提前退出）
- **BUSINESS_LOGIC**: 业务逻辑分支
- **ERROR_HANDLING**: 错误处理路径
- **DEFAULT_BRANCH**: else/default分支

2. **未覆盖原因分析**

针对每条语句，分析其未被覆盖的具体原因：
- 现有测试用例缺少什么输入条件？
- 需要什么样的前置状态才能触发该路径？
- 是否需要Mock特定的依赖行为？
- 是否存在测试数据准备不足的问题？


### Step 3: 覆盖率提升建议

根据Step 2的覆盖率不足根因分析，针对性地为每个未覆盖语句生成增量测试用例提供精确指导：

1. **触发条件推导**

明确指出触发该语句执行需要满足的条件：
- 输入参数的具体值或范围
- 依赖对象需要返回的值或抛出的异常
- 系统状态的前置要求

2. **测试场景建议**

为每条未覆盖语句设计具体的测试场景：
- 场景名称（简洁描述测试目的）
- 测试输入数据
- Mock配置（如需要）
- 预期结果或异常

3. **依赖分析**

识别测试该语句可能需要的：
- 需要Mock的外部依赖
- 需要准备的测试数据
- 可能的测试顺序依赖

4. **常见未覆盖场景的测试策略**

| 未覆盖类型 | 典型场景 | 推荐测试策略 |
|-----------|---------|-------------|
| **空值检查分支** | `if (obj == null)` | 传入null参数，验证异常或默认行为 |
| **异常抛出语句** | `throw new XxxException()` | 构造触发异常的条件，使用`assertThrows`验证异常类型和消息 |
| **异常捕获块** | `catch (IOException e)` | Mock依赖抛出异常，验证异常处理逻辑 |
| **Switch未覆盖case** | `case ADMIN:` | 为每个枚举值创建独立测试方法，使用`@ParameterizedTest` |
| **Switch default分支** | `default: throw new Exception()` | 传入非法枚举值或使用反射创建未知状态 |
| **循环未进入** | `for (Item item : list)` | 传入空集合`Collections.emptyList()`，验证空集合处理逻辑 |
| **循环提前退出** | `if (condition) break;` | 构造满足break条件的数据，验证提前退出行为 |
| **条件false分支** | `if (flag) {...} else {...}` | 设置flag为false，验证else分支行为 |
| **短路求值未覆盖** | `if (a && b)` | 分别测试：①a为false ②a为true但b为false ③a和b都为true |
| **边界值未覆盖** | `if (age >= 18)` | 测试边界值：17（刚好不满足）、18（刚好满足）、19（安全值） |
| **Optional空值路径** | `optional.orElse(default)` | 传入`Optional.empty()`验证默认值返回 |
| **三元运算符** | `flag ? a : b` | 分别测试flag为true和false两种情况 |
| **finally块** | `finally { cleanup(); }` | 验证正常执行和异常情况下finally都被执行 |
| **嵌套条件内层** | `if (a) { if (b) {...} }` | 构造a为true但b为false的场景 |
| **集合为空返回** | `if (list.isEmpty()) return;` | 传入空集合验证提前返回 |
| **Lambda异常路径** | `list.stream().map(...)` | 在stream操作中Mock抛出异常 |


## 最终输出

请为每一个未覆盖语句输出分析结论与覆盖率提升建议。

每条未覆盖语句的分析结论与覆盖率提升建议需要包含以下要素：
1. 未覆盖语句的基本信息
2. 根因分析
   - 为什么未被覆盖
   - 触发条件
   - Mock依赖需求<如有>
3. 具体的测试场景实现建议
   - 测试方法命名建议（遵循当前测试文件风格，例如given-when-then）
   - 输入参数
   - Mock配置<如有>
   - 预期结果
   - 完整的测试代码示例
4. 实现难度（EASY/MEDIUM/HARD）
5. 优先级（HIGH/MEDIUM/LOW），基于业务风险和测试价值
