# NexPro grammar

```text
program        -> (import | export | function | generator | record | class | interface | exception | enum | type_alias | statement)* EOF
import         -> "import" STRING ("as" IDENTIFIER)?
export         -> "export" IDENTIFIER ("," IDENTIFIER)*
function       -> "function" IDENTIFIER type_parameters? "(" parameters? ")" ("->" type)? decorators? function_body "end"
type_parameters -> "[" IDENTIFIER ("," IDENTIFIER)* "]"
decorators     -> "decorated" "by" expression ("," expression)*
generator      -> "generator" function
class          -> "class" IDENTIFIER ("extends" qualified)? ("implements" qualified ("," qualified)*)?
                  (("static"? function) | "abstract" IDENTIFIER)* "end"
interface      -> "interface" IDENTIFIER ("method" IDENTIFIER ("(" parameters? ")" "->" type)?)* "end"
enum           -> "enum" IDENTIFIER ("variant" IDENTIFIER)+ "end"
qualified      -> IDENTIFIER ("." IDENTIFIER)?
exception      -> "exception" IDENTIFIER
record         -> "record" IDENTIFIER "(" fields? ")" rule*
rule           -> "where" STRING "," expression "," STRING
fields         -> field ("," field)*
field          -> IDENTIFIER (":" type)? ("=" expression)?
parameters     -> parameter ("," parameter)* ("," rest_parameters)? | rest_parameters
rest_parameters -> "*" IDENTIFIER ("," "**" IDENTIFIER)? | "**" IDENTIFIER
type_alias     -> "type" IDENTIFIER "=" type
type           -> type_atom ("|" type_atom)*
type_atom      -> (IDENTIFIER ("." IDENTIFIER)? | "null" | collection_type | "(" type ")") "?"?
collection_type -> "list" "[" type "]" | "dictionary" "[" type "," type "]"
parameter      -> IDENTIFIER (":" type)? ("=" expression)?
function_body  -> statement*
block          -> statement*
statement      -> assignment
                | ("let" | "const") IDENTIFIER ":" type "=" expression
                | "global" IDENTIFIER "=" expression
                | "pass"
                | function | generator
                | "yield" expression
                | "say" expression
                | "if" expression block ("elif" expression block)* ("else" block)? "end"
                | "while" expression block "end"
                | binding "=" expression
                | "for" (IDENTIFIER | binding) "in" expression block "end"
                | "match" expression match_case+ ("else" block)? "end"
                | "break" | "continue"
                | "assert" expression
                | "try" block (catch_clause+ ("finally" block)? | "finally" block) "end"
                | "rethrow"
                | "throw" expression ("," expression)?
                | "return" expression
                | call
catch_clause   -> "catch" (IDENTIFIER | "(" IDENTIFIER (":" (IDENTIFIER | STRING))? ")") block
binding        -> "[" IDENTIFIER ("," IDENTIFIER)* "]"
match_case     -> "case" ("is" type ("as" IDENTIFIER)? | "value" expression) block
assignment     -> IDENTIFIER ("[" expression "]" | "." IDENTIFIER)* "=" expression
expression     -> logical_or ("??" logical_or)*
logical_or     -> logical_and ("or" logical_and)*
logical_and    -> logical_not ("and" logical_not)*
logical_not    -> "not" logical_not | comparison
comparison     -> addition (comparison_op addition)?
comparison_op  -> "==" | "!=" | "<" | "<=" | ">" | ">="
addition       -> multiplication (("+" | "-") multiplication)*
multiplication -> unary (("*" | "/" | "//" | "%") unary)*
unary          -> ("+" | "-") unary | power
power          -> postfix ("**" unary)?
postfix        -> primary ("?"? ("[" subscript "]" | "." IDENTIFIER))*
subscript      -> expression | expression? ":" expression? (":" expression?)?
list           -> "[" arguments? "]" | "[" comprehension "]"
comprehension  -> expression iteration
iteration      -> "for" (IDENTIFIER | binding) "in" expression ("if" expression)?
dictionary     -> "{" (entry ("," entry)* | entry iteration)? "}"
entry          -> expression ":" expression
primary        -> NUMBER | STRING | INTERPOLATED_STRING | "true" | "false" | "null"
                | dictionary | list | tuple | call | member | lambda | IDENTIFIER | "(" expression ")"
tuple          -> "(" ")" | "(" expression "," (expression ("," expression)* ","?)? ")"
lambda         -> "|" (IDENTIFIER ("," IDENTIFIER)*)? "|" expression
member         -> IDENTIFIER "." IDENTIFIER
call           -> (IDENTIFIER | member) "(" call_arguments? ")"
call_arguments -> call_argument ("," call_argument)*
call_argument  -> (IDENTIFIER "=" | "*" | "**")? expression
arguments      -> expression ("," expression)*
```

A `return` statement is valid only inside a function, including a nested
`if` or `while` block within that function.

`break` and `continue` are valid only inside a loop.

An interpolated string starts with `f"` or `f'`. Fields in braces contain ordinary expressions.

Nested functions are declared inside function bodies. A yield statement is valid inside a generator body outside its cleanup blocks. Rethrow is valid in a catch handler.
