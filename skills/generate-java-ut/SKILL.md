---
name: generate-java-ut
description: This skill provides a structured approach to creating unit tests for Java functions, ensuring that context information is retrieved in an orderly manner, Mock objects are analyzed, and a comprehensive test plan is generated before producing the final unit test code. It is designed for scenarios where unit tests need to be generated for a target function that align with user specifications.
allowed-tools: Read, Write, Edit, Glob, Grep, CodeSemanticSearch
metadata:
  language: java
---

# Test Case Authoring
## Overview
When an Agent needs to create a test plan and generate unit tests for a target Java function, it should generally follow the workflow below:
Step 1: Dependency Information Collection
Step 2: Context Information Collection
Step 3: Mock Object Analysis
Step 4: Test Class Code Output
If the Agent detects that information required for a given phase is missing, it must refer to the corresponding phase workflow to complete the required information collection and output.
## Phase Directory

### Dependency Information Collection
See **"Phase 1: Test Framework Dependency Information Collection"**

### Context Information Collection
See **"Phase 2: Context Information Collection"**

### Mock Object Analysis
See **"Phase 3: Mock Object Analysis"**

### Test Class Code Output
See **"Phase 4: Test Class Code Output"**


## 0. Global Constraints

### Tool Usage Constraints:
During unit test planning and authoring, you are restricted to using the following tools. You must strictly adhere to the tool names and parameter specifications:
- **Read**
- **Glob**
- **Grep**
- **CodeSemanticSearch**
- **Write**
- **Edit**
### Working Language:
ALWAYS use **ZH-CN(简体中文)** as your working language

### Forbidden Actions:
- During all DT subagent operations, the code under test (including production classes, services,
  repositories, domain objects, and any non-test source files) is strictly read-only.
    - You MUST NOT modify, rewrite, refactor, or regenerate the code under test.
    - You MUST NOT create alternative implementations, wrapper classes, or modified copies
      of the code under test.
    - You MUST NOT adjust production code logic, method signatures, visibility, or behavior
      to accommodate unit tests.

## Phase 1: Test Framework Dependency Information Collection (Internal)

This phase is an **internal preparation step** executed silently by the agent.

The agent MUST explore the project's build configuration files (e.g., pom.xml or Gradle files)
to identify the dependencies required for writing unit tests, including but not limited to:

- Unit test framework (e.g., JUnit 4 / JUnit 5 / TestNG)
- Mock framework (e.g., Mockito / PowerMock / EasyMock)
- Auxiliary testing libraries (e.g., assertj / hamcrest / spring-test / mockito-inline)

### Visibility and Output Constraints (MANDATORY)

- This phase is **NOT a user-visible step**.
- The agent MUST NOT:
    - Explicitly state that it is performing or has completed "Phase 1"
    - Output, summarize, list, or explain any collected dependency information
    - Mention framework names, versions, artifact IDs, or scopes in the final response

- All information collected in this phase is for **internal reasoning and downstream task execution only**.

### Framework Confirmation Rules

- The agent MUST NOT make assumptions about the testing or mocking framework.
- If the required framework information cannot be confidently confirmed:
    - The agent MUST continue searching and reading relevant build files
    - This includes traversing parent directories if necessary
- The agent may proceed to subsequent phases ONLY after the framework setup is confirmed internally.

### Execution Guidance (Internal Only)

STEP 1: Confirm the relative path of the file containing the target function.
STEP 2: Locate and read applicable build files along the directory hierarchy
(e.g., pom.xml, build.gradle, build.gradle.kts) to extract test-related dependencies.
---

## 2. Phase 2: Context Information Collection

This phase is an **internal preparation step** executed silently by the agent.

The agent MUST explore the project's build configuration files (e.g., pom.xml or Gradle files)
to identify the dependencies required for writing unit tests, including but not limited to:

- Unit test framework (e.g., JUnit 4 / JUnit 5 / TestNG)
- Mock framework (e.g., Mockito / PowerMock / EasyMock)
- Auxiliary testing libraries (e.g., assertj / hamcrest / spring-test / mockito-inline)

### Visibility and Output Constraints (MANDATORY)

- This phase is **NOT a user-visible step**.
- The agent MUST NOT:
    - Explicitly state that it is performing or has completed "Phase 1"
    - Output, summarize, list, or explain any collected dependency information
    - Mention framework names, versions, artifact IDs, or scopes in the final response

- All information collected in this phase is for **internal reasoning and downstream task execution only**.


### 2.0 General Principle: Efficient Context Retrieval
Explore the project efficiently using the following steps:
- Step 1: If you find multiple context items introduced within the same method file, prioritize using the Read tool to inspect that file, which is a one-time read to obtain multiple context items.
  For single context queries, use:
- Step 2: If Step 1 does not yield the required identifier definition, use the Grep tool to locate occurrences of an identifier or code snippet, then use Read to inspect the relevant definition.
- Step 3: For parameters/variables/fields that are hard to construct or lack setters, consider using mocking/reflection (if supported) to construct and configure them.


### 2.1 Return Type Information Collection for the Target Function

#### 2.1.1 Purpose
By exploring the project and dependency code, understand the return type’s **actual creation/construction path** (not just "how to new an object"), and collect key fields related to the return value and how they can be accessed/set. This provides a reliable basis for later assertion design and branch coverage.

#### 2.1.2 Mandatory Requirements
- For return type construction/creation, you must confirm at least **one viable path** and note its prerequisites (e.g., required parameters, validation constraints, immutability).
- You must cover two categories:
    1) **How the return value is produced**: whether the function returns a newly created object, a factory result, a cached value, an aggregated collection result, a framework-built object, or a pass-through value/object.
    2) **Observable points**: which fields/properties/collection elements can be stably read for assertions (getter/record accessor/public field/toString), and whether those values are affected by defaults or computed logic.
- For "logic-related fields":
    - Collect only fields/properties directly tied to the function’s logic (conditional outcomes, aggregation counts, branch-dependent return content).
    - You must confirm **how to read** those fields (getter/accessor/public field/collection element/key lookup), not merely their existence.

#### 2.1.3 Execution Steps
1) **Determine the return shape**
    - Record the static signature: T / Optional<T> / List<T> / Map<K,V> / Stream<T> / void, etc.
    - If generic: confirm actual type parameters come from method signature, class generics, or inferred sources (call site/field type).

2) **Locate the return type definition (including key dependencies)**
    - Read the return type definition: class/interface/record/enum, visible construction entry points, fields, and accessors.
    - If interface/abstract: locate likely implementation sources (project implementations, third-party implementations, factory-returned concrete classes).
    - If third-party: locate official construction entry points and immutability/default rules (based on source/docs).

3) **Confirm the "actual creation path" (core)**
    - In the target function, locate the return statement source and distinguish patterns (record internally):
        - Direct new / builder / factory creation and return
        - Pass-through of downstream method return
        - Retrieval from field/cache/singleton/context
        - Collection/Map/Stream aggregation return (collect/toList/toMap, etc.)
        - Conditional branches returning different subtypes/instances
        - Constants/enums/empty collections/Optional.empty, etc.

4) **Collect construction entry points (cover major possibilities)**
    - Direct construction:
        - Constructors (overloads, visibility restrictions)
        - setter / fluent setter
        - builder (Lombok @Builder/@SuperBuilder, or manual Builder)
        - static factories (of/valueOf/from/create/builder, etc.)
    - Immutable/special types (must cover):
        - record: canonical/compact constructor only
        - enum: fixed value set
        - Optional: empty/of/ofNullable
        - Collections: List.of/Set.of/Map.of, Collections.emptyXxx/singletonXxx, new ArrayList/HashMap
        - Stream: Stream.of/Collections.stream/IntStream, etc.
        - primitive/value/time types: LocalDate/Instant/Duration/BigDecimal/UUID, etc.
    - Framework/serialization creation (when necessary):
        - Jackson/Gson deserialization (ObjectMapper.readValue, etc.)
        - Spring binding/proxy objects (AOP proxy, @ConfigurationProperties binding)
    - Hard-to-construct types (must identify and record alternative strategy entry points, but do not output solutions):
        - No public constructors, final + complex invariants, strong validation objects (only via factory/parser/framework)
        - System-resource-dependent return objects (file/network/clock/thread): record injectable/mockable source points

5) **Collect logic-related observable fields/properties (collect only, do not output)**
    - Infer from target function logic which return contents vary: field values, collection size, Map key set, Optional presence, subtype differences.
    - Confirm access method for each observable point: getter/record accessor/key/iterator, etc.
    - If computed: confirm computation source (direct calculation/downstream return/default/constructor assignment).

6) **Collect field assignment and default rules**
    - For key fields: confirm whether the source is constructor params, builder params, setters, or internal computation/defaults.
    - If defaults/derived fields exist: confirm where defaults are applied (field init, constructor, builder default, @Builder.Default).

#### 2.1.4 Errors to Avoid
- Do not assume a no-arg constructor or setters exist; verify via source.
- Do not assume a builder exists; locate the entry point and required fields.
- Do not assume collections are mutable; verify List.of (immutable) vs new ArrayList (mutable).


---

### 2.2 Input Parameter Information Collection for the Target Function

#### 2.2.1 Purpose
Ensure unit tests can construct **compilable, runnable, branch-controllable** input objects; consolidate construction knowledge into reusable strategies for later test generation and coverage iteration.

#### 2.2.2 Mandatory Requirements
- For each parameter type, confirm at least one viable construction/acquisition method and define its **minimum viable form** (passes compilation/validation/non-null constraints).
- Dimensions must cover:
    - **Parameter source**: how callers obtain the parameter (new/factory/container injection/static access/deserialization/framework injection).
    - **Construction method**: how to instantiate, set fields, satisfy validation/invariants.
    - **Key fields**: only fields likely to affect logic (conditions, loop bounds, exception triggers, external call inputs).
    - **Constraints**: @NotNull/@Size/@Min/@Max/enum ranges, pre-validation, format requirements (JSON/UUID/date).
    - **Dependencies**: consistency constraints between parameters (e.g., field A constrains legal range of field B).

#### 2.2.3 Execution Steps
1) **List target function parameters**
    - Record: parameter name, type (with generics), nullability, varargs, whether collection/array/Optional.
    - If interface/abstract: note potential implementations (project impl, third-party impl, test doubles).

2) **Locate parameter type definitions**
    - Read: class/interface definition, fields, constructors, builder, factory methods, static methods, inheritance.
    - Read: annotation constraints (Bean Validation, Jackson, Lombok), default strategies (field init/constructor assignment).

3) **Collect constructible paths**
    - Direct construction:
        - constructors (public/protected/package-private)/overloads
        - setter / fluent setter
        - Lombok Builder (@Builder/@SuperBuilder)
        - factory methods (static of()/valueOf()/from()/create()/builder())
    - Container/framework paths (when necessary):
        - Spring/Guice injection acquisition (ApplicationContext/constructor-injected products)
        - configuration/properties binding objects (@ConfigurationProperties)
    - Deserialization/parsing paths (when necessary):
        - Jackson/Gson (ObjectMapper.readValue)
        - JSON/XML/Proto/Avro parsing
    - Collection/map/optional types:
        - minimal instances (empty/singleton/mutable)
        - Optional.empty/of
        - arrays and varargs construction
    - Enums/constants:
        - enum value set
        - recommended constant values
    - Time/value/id types:
        - typical construction patterns and format constraints (LocalDate/Instant/Duration/BigDecimal/UUID, etc.)
    - Hard-to-construct types (must cover):
        - final classes, no public constructors, complex invariants
        - objects created via factory/parser/framework
        - third-party objects (prefer official APIs)
        - I/O/system-resource-dependent objects (file/network/thread/clock) — collect replacement points only (mock/fake/test double), do not output solutions

4) **Collect key fields**
    - Internally identify which fields may affect control flow/exceptions/external call inputs/boundary behavior
    - Collect: legal ranges, defaults, nullability, inter-field constraints

5) **Locate field construction/assignment methods**
    - For fields that cannot be directly set:
        - builder chain, constructor param mapping, withXxx methods, copy/clone, record construction
        - required params and default strategies of static factories
    - For nested objects:
        - recurse one level (only until constructable), avoid infinite expansion

6) **Form "minimum viable parameter construction strategies" (internal structured record)**
    - For each parameter, store internally (not shown to the user):
        - MVP construction method
        - alternative construction method(s)
        - key fields and constraints
        - dependency points that must be mocked (e.g., resource handles inside parameter)

---

### 2.3 Initialization Information Collection for the Class Under Test

#### 2.3.1 Purpose
By exploring project code and runtime context, clarify **how the class under test is correctly created and initialized**, including construction strategy, dependency injection, lifecycle management, and required context conditions, providing reliable evidence for later test object creation, dependency replacement, and behavior control.

#### 2.3.2 Required Information to Collect
- Whether the class under test is framework-managed:
    - Spring Bean annotations (@Component / @Service / @Repository / @Configuration, etc.)
    - AOP proxies or lifecycle callbacks (@PostConstruct, etc.)
- Instance creation entry points:
    - Available constructors (visibility, parameter list, overloads)
    - builder / factory / static getInstance
- Dependency injection strategies (confirm each):
    - constructor injection (preferred constructor, @Autowired constructor)
    - field injection (@Autowired/@Inject)
    - setter injection
    - framework auto-wiring (Spring/Guice)
- Dependency forms:
    - repository / client / service / util
    - interface / abstract / final class
- Static or implicit dependencies:
    - static fields / static methods
    - singleton / enum singleton
    - ThreadLocal / ContextHolder
- Special context requirements:
    - configuration (@Value / properties / yaml)
    - environment variables / system properties
    - clock / thread pool / I/O resources

#### 2.3.3 Execution Steps
1) **Locate the class under test definition**
    - Locate source and record package path, modifiers, inheritance, implemented interfaces.
    - Note framework-related annotations (Spring, Jakarta, Lombok, etc.).

2) **Confirm whether the class is framework-managed**
    - Determine whether it is a Spring Bean or managed by other IoC containers.
    - If yes:
        - confirm scope (singleton/prototype/request, etc.)
        - note if it may be proxied (AOP/transactions/caching)

3) **Analyze constructors and instance creation strategy**
    - List all constructors:
        - parameter count
        - parameter types
        - visibility (public/protected/package-private)
    - Confirm the constructor actually used:
        - @Autowired constructor
        - only-one-constructor implicit injection
    - Locate whether there is:
        - builder
        - static factory (create/of/getInstance, etc.)

4) **Collect dependency injection info (collect only, do not output solutions)**
    - For each dependency field:
        - source (constructor param / field injection / setter)
        - type (interface / abstract / concrete)
        - replaceability (final/static?)
    - If dependencies come from parent classes:
        - include them as well

5) **Identify static and implicit dependencies (must cover)**
    - static util / static client
    - singleton access points (XxxHolder / Xxx.INSTANCE)
    - ThreadLocal / Context / SecurityContext, etc.
    - Record access entry points and lifecycle traits

6) **Collect initialization and lifecycle logic**
    - Whether it has:
        - @PostConstruct
        - init methods
        - important logic in constructor
    - Assess whether these affect the target function’s behavior or required pre-state

7) **Collect required runtime context conditions**
    - configuration sources (@Value / config classes / constants)
    - environment variables / system properties
    - external resource dependencies (file path, network address, etc.)
    - Only record dependency points; do not generate mock/stub solutions in this phase

#### 2.3.4 Errors to Avoid
- Do not assume the class can be instantiated via a no-arg constructor.
- Do not ignore inherited or framework-injected implicit dependencies.
- Do not ignore static / singleton / ThreadLocal dependencies.
- Do not output Mock strategies or test code in this phase.

Note: Your goal in this phase is to **fully understand how the class under test is correctly created and becomes usable**, not how to construct it in tests. All conclusions must be based on code and configuration facts.

---

## 3. Phase 3: Mock Object Analysis

### 3.1 Value of Mocking
Replace dependencies that are difficult to construct or execute realistically (database/network/redis/file system, etc.) with Mock stubs to enable stable branch coverage.

### 3.2 Mock Decision Principles (Must Follow)

1) **Mock boundary dependencies**

Should Mock:
- database access layers (Repository / DAO)
- external API calls (HTTP Client)
- file system operations
- message queues
- cache services
- time-related dependencies (`Clock`)

Should NOT Mock:
- simple utility / helper methods
- pure computation logic
- value objects (Value Objects)
- **JDK standard library methods** (e.g., `java.lang`, `java.util`, `java.time`, `java.math`)
    - Examples include:
        - `String`, `Objects`, `Optional`
        - `Collections`, `List`, `Map`, `Set`
        - `Math`, `BigDecimal`
        - `LocalDate`, `Instant`, `Duration`
        - `System`
    - These methods are deterministic, stable, and well-tested, and mocking them
      usually reduces test readability and reliability rather than improving coverage.

2) **Minimize Mock scope**: Only Mock methods proven necessary; no need to mock everything. Self-check principles:
- logic depends on infrastructure (database/Redis/message queue/file system)
- located at critical branch entry points and return construction is complex

3) **Do not Mock the class/method under test**: Mock exists only for branch coverage and external dependency isolation; do not mock the class under test or the target method itself.

```java
// 正确：Mock 外部依赖
@Mock
private UserRepository userRepository;

// 正确: 被测对象不要 Mock，使用@InjectMocks注入是一种选择
@InjectMocks
private UserService userService;

// 不建议：Mock 被测对象的部分方法，除非被测类的其他函数中有需要Mock的函数，否则不建议这样做
@Spy
private UserService userService;
```

## 3.3 Mock Prohibitions and Limitations

- **Prohibited**: Mocking private methods.
- **Prohibited**: Mocking `final` methods (unless the project explicitly supports and enables inline mocking, and this is confirmed in the POM).
- **Restricted**: Static mocking is only allowed if `mockito-inline` or Mockito **3.4+** is configured in the POM.
- If mocking is impossible due to framework limitations, you must adjust inputs or internal state to trigger the required branches.

## 3.4 Mock Coding Patterns (Choose per Scenario)

### 3.4.1 Static Method Mocking (Mockito static)

Use **only** when static mocking support is confirmed (e.g., `mockito-inline` or Mockito 3.4+ is configured):
```java
try (MockedStatic<StringUtils> stringUtilsMock = mockStatic(StringUtils.class)) {
        // void 静态方法
        stringUtilsMock.when(() -> StringUtils.setString(Mockito.anyString()))
        .thenAnswer(invocation -> null);

        // 非 void 静态方法
        stringUtilsMock.when(() -> StringUtils.getString("api.url"))
        .thenReturn("http://test-api.example.com");

        }
```
#### 3.4.2 Mocking Other Methods in the Class Under Test (spy + doReturn)
```java
UserService spyService = Mockito.spy(realService);
        doReturn(true).when(spyService).validateUser(anyString());
```
#### 3.4.3 Standard Dependency Mocking (when / thenReturn)
```java
when(dep.query(any())).thenReturn(result);
        when(dep.query(any())).thenThrow(new RuntimeException("..."));
```
#### 3.4.4 void Methods (doNothing / doThrow)
Important:
doNothing() and doThrow() must only be used for methods with a void return type.

These APIs are designed specifically for stubbing void methods.
Using them on methods that return a value is invalid and misleading.
```java
doNothing().when(dep).save(any());
        doThrow(new IllegalStateException("...")).when(dep).save(any());
```
#### 3.4.5 Chained Calls
```java
// When you need to mock chained calls
when(httpClient.get(anyString())
        .header(anyString(), anyString())
        .execute())
        .thenReturn(response);

// Or use RETURNS_DEEP_STUBS (use with caution)
@Mock(answer = Answers.RETURNS_DEEP_STUBS)
private HttpClient httpClient;
```

### 3.5 Execution Steps
STEP 1: **Locate function call definitions**: Search the project for function call definitions within the target function to understand return values, parameters, and logic.
STEP 2: **Analyze Mock necessity**：Decide whether the call should be mocked based on the rules in Sections **3.2** and **3.3**.
STEP 3: **Select an appropriate Mocking approach**: Choose the most suitable mocking style based on Section **3.4**.

## 4. Phase 4: Test Class Code Output
### 4.1 Output Requirements (Mandatory)
Use the **Write** tool to create a unit test file from scratch, or use the **Edit** tool to incrementally update an existing unit test file.
The final unit test file **must** include the following elements:
- package declaration
- import statements
- Test class definition corresponding to the class under test
- Setup / fixture method (@BeforeEach or @Before)
- All test methods

All generated unit test classes MUST be declared as public.

The class declaration MUST start with public class.

package-private, protected, or omitted access modifiers are strictly forbidden.

If a test class is not declared public, the output is considered invalid and must be regenerated.

Additional requirements:
- Use the testing and mocking frameworks confirmed in the project **POM** (e.g., JUnit4 vs. JUnit5, Mockito vs. PowerMock).
- Assertions should use the project’s preferred assertion library; if the POM does not explicitly specify one, default to basic JUnit / Mockito assertions.
- Maintain high readability: each test method must follow the **Arrange / Act / Assert** pattern and use clear, descriptive naming.
- Every test class **must be declared as a `public` class**.
### Recommended Code Structure (Optional but Recommended)
- @ExtendWith(MockitoExtension.class) (JUnit5 + Mockito)
- @Mock dependencies, @InjectMocks class under test (for clear constructor / field injection)
- Wrap static mocking with try-with-resources to avoid polluting other test cases.
##  4.3 Code Output Rules
（1）The final test code must be produced only via the Write tool or Edit tool.
（2）Do not output fragmented code or code missing import or package declarations.

## Failure and Fallback Strategies
(1) If at any phase you cannot confirm required type definitions, construction methods, or key field assignments, you must continue using tools to search and fill gaps. Do not proceed directly to test case design or code writing.
(2) When external dependencies cannot be mocked, try:
- Using real objects
- Adjusting input parameters, or
- Setting internal state to trigger the desired branches.
