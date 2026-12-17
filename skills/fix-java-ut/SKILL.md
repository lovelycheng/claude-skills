---
name: fix-java-ut
description: This skill provides a structured and expert-driven approach to validating and repairing the correctness of generated unit tests. It ensures both compilation and runtime correctness by leveraging specialized validation tools and expert repair strategies for common and complex test failures. Compared to ad-hoc debugging, this skill offers more efficient and reliable resolution paths. It is particularly suited for validating the correctness of newly generated unit tests and is strongly recommended before proceeding to further coverage or quality optimization.
allowed-tools: Read, Write, Edit, Glob, Grep, GetErrorMessage, Bash
metadata:
  language: java
---


当用户提供测试文件和被测方法签名后，先制定覆盖率提升的任务规划，再按照顺序执行以下步骤。

## 执行步骤

### Step 1: 获取当前错误信息

1. **目标**
   获取当前测试文件的错误信息。

2. **动作**
   务必使用`GetErrorMessage`工具，传入测试文件的绝对路径，获取测试文件错误信息，包括编译错误或执行错误信息。

3. **输出内容**
   调用`GetErrorMessage`工具的返回结果。

4. **下一步**
   根据`GetErrorMessage`工具的返回结果判断是否需要进行修复，如不存在错误则结束，如存在错误需要修复则进入 Step 2。


### Step 2: 上下文信息收集

1. **目标**
   根据Step 1的输出内容，深入分析导致错误的根本原因，识别需要额外收集的上下文，为生成修复后的代码提供指导。

2. **原则**
   所有上下文信息的收集都围绕被测函数所在的文件以及被测函数的定义展开：
   通过如下的步骤探索项目，补足对应的上下文信息：
- Step 1：如果你发现多个上下文信息的引入都位于同一个方法文件中，优先使用Read工具去检索该文件这是一种一次性读取多个上下文信息的方式
  对于单个上下文的查询，采用如下步骤：
- Step 2：若Step 1 无法获取你所需要的identifier定义，则使用先使用Grep工具查询某个identifier或者代码片段出现的位置，再使用Read获取该代码片段或者identifier的定义。
- Step 3：对于构造困难或者未提供设置方法的参数/变量/fields，在支持通过Mock/反射等能力构造参数值的情况下，考虑使用这些方式进行构造和设置。
---
上下文信息收集完成后可进入 Step 3


### Step 3: 生成修复后的测试代码

1. **输出要求**（必须）
   必须通过Edit工具输出修复后的测试文件


### Step 4: 校验修复结果

1. **目标**
   测试文件修复后务必再次使用`GetErrorMessage`工具验证修复结果，如不存在错误则结束，如存在错误需要修复则返回 Step 2。
