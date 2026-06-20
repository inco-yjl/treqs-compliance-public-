# treqs demo

A few demos to show how to work with treqs

TReqs aims to be as lightweight as possible.
We simply add fantastic traceability capabilities to text files.
This allows to manage traceability in git and other version control systems.

## Demo 1: Create and list treqs elements

Let's start simple and add a requirement to a text file in an empty directory.

[![asciicast](https://asciinema.org/a/JiK249DhMTJQ4WaeY3kCaHm9N.svg)](https://asciinema.org/a/JiK249DhMTJQ4WaeY3kCaHm9N)

## Demo 2: Use treqs create to create a second requirement

``treqs create`` will automatically generate a unique id and write it to the command line. We pipe it into our requirements file to store it. Alternatively, just have it printed on the command line to copy & paste it to its correct space.

[![asciicast](https://asciinema.org/a/SQoXPVpUQn81NPbO1iLWmVQb6.svg)](https://asciinema.org/a/SQoXPVpUQn81NPbO1iLWmVQb6)

## Demo 3:

``treqs check`` will check whether all treqs-elements are formulated according to a given metamodel, the "type and traceability information model" (ttim). We use yaml to define this metamodel and by default, treqs searches for a file ``ttim.yaml`` in the folder where it is executed.

[![asciicast](https://asciinema.org/a/JJdLydeJqTvYB0hbIRzDvQgbT.svg)](https://asciinema.org/a/JJdLydeJqTvYB0hbIRzDvQgbT)


## Demo 4: treqs demo 4 - use treqs-links

We specify mandatory links in ``ttim.yaml`` and use ``treqs check`` to find all violations to this new rule. We then add ``<treqs-link/>`` to the elements to satisfy the new rule and use `treqs list` to show both incoming and outgoing links.

[![asciicast](https://asciinema.org/a/PGe34IapOykhDTWx8fdIKYp6Z.svg)](https://asciinema.org/a/PGe34IapOykhDTWx8fdIKYp6Z)


## Next steps

If you have followed the above steps on your own machine, we encourage you to try the following:

- Delete the second requirement and run treqs check to verify that dead links are found
- Organize your requirements
  - Try out your favorit markdown renderer to see the formatted requirements. Play around with different headings and formattings.
  - Create new requirements in a different file, even in a subfolder
- Expand the ttim to include tests. Add treqs-elements to the header of automated tests or any source code (within a block comment of the target language.)
  - Remember: The label shown in treqs list is the first none-empty line of an treqs-element. Try to add the opening treqs-element tag before and the closing treqs-element tag after a method. The method signature will than automatically become the label, which may be useful in certain use cases.
  