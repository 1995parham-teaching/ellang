# Compiler project

![](images/compiler-meme.png)

In this project we want to write a compiler and we have actually no idea how to do it right now, so we are gonna learn 
and code and share our experiences with you step by step.<br/>

The first thing I like to do is to study this [documentation](http://www.dabeaz.com/ply/ply.html)<br/>
I strongly recommend that you study the link above but I'm going to write a summary too.<br/>

## 101
I'm a newbie so I decided to first write a compiler for a very simple language and then write a bigger better one. I'm 
going to put my exercises in the 101 folder. In this folder I want to write a compiler for a simple calculator which can
only do plus, minus, times and division.

#### Tokenizer
The vary first thing a compiler needs to do is to tokenize the input. To do this it needs a `TOKEN LIST` that defines all 
of the possible token names.
**Note**: Everything in here is so implicit 😠. For example to define the token list we should write `tokens` 😐 or to 
specify each token we make declarations with a special prefix `t_` to indicate that it defines a token.

##### Token specification
Token is specified by regex like   t_PLUS = r'\+'<br/>
**Note**: `r` in the beginning of the regex means raw string and we use `\` because `+` itself has a meaning in regex
(it means one or more) we want to say we mean the '+' character itself.<br/>
If some kind of action needs to be performed a token rule can be specified as a function.

**Pay attention**: <br/>
1.All tokens defined by functions are added in the same order as they appear in the lexer file.<br/>
2.Tokens defined by strings are added next by sorting them in order of decreasing regular expression length (longer 
expressions are added first).<br/>
So suppose you define two regex for '=' and '==', if the rules are defined by strings everything is ok but if they are 
defined by functions then you should be careful to put '==' rule before '=' rule. 



