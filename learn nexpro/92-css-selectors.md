# 92. Selectors, combinators, and specificity

Selectors match elements by type, class, ID, attribute or state. Combinators describe relationships, including descendants, direct children, adjacent siblings and later siblings. Specificity helps resolve competing declarations within the same cascade context.

On the Documentation Page, compare `.sample > p`, `.sample p.demo-message` and `#specificity-winner`. The heading inherits its color. The first paragraph receives the ID rule.

**Practice.** Predict the winning color for each paragraph before opening the browser inspector. Then exchange the order of rules with equal specificity.

[Stylesheet source](../examples/css-course/styles.pa)
