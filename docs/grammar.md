# NexPro grammar

```text
program        -> (import | export | function | record | type_alias | statement)* EOF
import         -> "import" STRING ("as" IDENTIFIER)?
export         -> "export" IDENTIFIER ("," IDENTIFIER)*
function       -> "function" IDENTIFIER "(" parameters? ")" ("->" type)? function_body "end"
record         -> "record" IDENTIFIER "(" fields? ")" rule*
rule           -> "where" STRING "," expression "," STRING
fields         -> field ("," field)*
field          -> IDENTIFIER (":" type)? ("=" expression)?
parameters     -> parameter ("," parameter)*
type_alias     -> "type" IDENTIFIER "=" type
type           -> type_atom ("|" type_atom)*
type_atom      -> (IDENTIFIER ("." IDENTIFIER)? | "null" | collection_type | "(" type ")") "?"?
collection_type -> "list" "[" type "]" | "dictionary" "[" type "," type "]"
parameter      -> IDENTIFIER (":" type)? ("=" expression)?
function_body  -> statement*
block          -> statement*
statement      -> assignment
                | "say" expression
                | "if" expression block ("elif" expression block)* ("else" block)? "end"
                | "while" expression block "end"
                | binding "=" expression
                | "for" (IDENTIFIER | binding) "in" expression block "end"
                | "match" expression match_case+ ("else" block)? "end"
                | "break" | "continue"
                | "assert" expression
                | "try" block "catch" (IDENTIFIER | "(" IDENTIFIER ")") block "end"
                | "throw" expression ("," expression)?
                | "return" expression
                | call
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
                | dictionary | list | call | member | lambda | IDENTIFIER | "(" expression ")"
lambda         -> "|" (IDENTIFIER ("," IDENTIFIER)*)? "|" expression
member         -> IDENTIFIER "." IDENTIFIER
call           -> (IDENTIFIER | member) "(" call_arguments? ")"
call_arguments -> call_argument ("," call_argument)*
call_argument  -> (IDENTIFIER "=")? expression
arguments      -> expression ("," expression)*
```

A `return` statement is valid only inside a function, including a nested
`if` or `while` block within that function.

`break` and `continue` are valid only inside a loop.

An interpolated string starts with `f"` or `f'`. Fields in braces contain ordinary expressions.
