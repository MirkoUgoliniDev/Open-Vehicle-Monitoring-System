This is a temporary directory used for yacc and lex intermediary
files.

The component's CMakeLists.txt controls the compilation (BISON_TARGET
and FLEX_TARGET). It does the equivalent of:

  $ bison -o yacclex/dbc_parser.cpp --defines=yacclex/dbc_parser.hpp
          src/dbc_parser.y

  This produces dbc_parser.cpp and dbc_parser.hpp

  $ flex -o yacclex/dbc_tokeniser.cpp
         --header-file=yacclex/dbc_tokeniser.hpp src/dbc_tokeniser.l

  This #include the dbc_parser.hpp and produces dbc_tokeniser.cpp

  Then dbc_tokeniser.cpp and dbc_parser.cpp are compiled as normal

We use ‘yacclex’ as a temporary path, to keep these auto-generated code
files separate.

The behaviour of bison is that ‘-o’ outputs both .hpp and .cpp files
(from the ‘-o’ directive). If think byacc may behave differently. We
need both the header and code files, and they need to be named .hpp
and .cpp as they need to produce c++ code. The dbc_tokeniser is in C,
as Lex only really supports C and we can “extern C” the stuff we need
when we access it (there is not much).
