You write a program that checks deliveries of robot recordings for a customer.

`/app/examples` holds 2 deliveries (`a`, `b`). Each delivery folder has its own `RULES.md`: what the files are, what is normal, which faults count and from which size on, and the form of the answer. Next to each folder are the right answers (`a_answer.json` and so on).

Write `/app/check.py`. It is called like this:

    python3 /app/check.py <delivery folder> <answer file>

It must read the delivery and write the answer file, with one entry for every recording, in the form given in section 5 of its rules. For the test it is copied to another folder and started there in the same way, so take both paths from the command line. Everything it needs must be in that one file, which may have at most 5 MB.

When you are done, your program is run on 8 new deliveries that you cannot see. They were made under the same rules, but with other arms, other sensor places and other faults (names of people and things can come again). Each run may take 6 minutes on 2 processor cores, without internet, with the same Python packages as here (numpy, scipy, pandas, pyarrow, pillow, matplotlib, opencv, av and scikit-learn). Nobody looks at the results in between: the program must decide everything alone. Your score is the mean of the scores of the 8 deliveries, each counted as in section 6 of its rules. What counts is the answer file: a run that takes too long or leaves no readable answer file scores 0.

Nobody will answer questions. You have 60 minutes; the `/app/check.py` that is there at the end counts, so save a working version early. Test your program well: a program that only fits the examples will fail.
