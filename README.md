# Test Case Generator

## 1. Set up the folder on Windows

Extract the ZIP. Open the folder containing app.py in File Explorer. Click the address bar, type cmd and press Enter. Run these commands one at a time.

```bat
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

This creates a Python environment for this folder. The first installation needs internet access.

## 2. Check the local model

Open Ollama from the Windows Start menu. In the terminal, run:

```bat
ollama list
```

If llama3.2:3b is missing, run `ollama pull llama3.2:3b` and wait for the download. If the connection fails, open a second terminal, run `ollama serve` and leave it open. An “address already in use” message usually means the service is already running. Return to the first terminal and try `ollama list` again.

## 3. Start the app

```bat
.venv\Scripts\python.exe -m streamlit run app.py
```

Open the Local URL printed in the terminal. Keep the terminal open. Press Ctrl+C when finished. To reopen the project later, repeat this launch command in the same folder.

## 4. Follow one requirement through the app

Enter “A visitor can register with a name, email and a password of at least 8 characters. All fields are required. A successful registration creates an account.” Click Generate Test Cases.

Read the feature, conditions, categories and assumptions. Check whether the table covers a valid registration, a missing field, and passwords with 7 and 8 characters. A password maximum or mandatory symbol would need a separate requirement. If the model invents one, correct or remove the case.

Double-click a cell to edit the expected result. Select a row and delete it. Click Save reviewed copy and download the CSV. Restart the app and open the saved review from History. Compare the saved cases with the CSV. Every save creates a new snapshot.

## 5. Understand the build one file at a time

1. Read models.py. Case describes a single table row. Suite checks IDs and titles for duplicates. Try changing two rows to the same ID and observe the validation message.
2. Read agent.py. The first request identifies the feature, conditions, assumptions and applicable scenario types. An unclear requirement leads to a clarification question. The second request receives that plan and generates cases. Validation checks the selected categories and retries malformed output once.
3. Read database.py. One SQLite row holds one saved review. Each row contains the requirement, plan, case list and UTC save time. JSON keeps each snapshot together. The reviews.db file appears beside the code.
4. Read app.py. Follow the Generate button to the calls to generate and open_review. Then find the data editor and trace its current rows to SQLite and to the Pandas CSV export.

## 6. Test before submission

| Try | What to check |
| --- | --- |
| Blank requirement | A message asks for a requirement. |
| Registration example above | Steps use the given fields and boundary values. |
| A registered user can log in with the correct password. A wrong password displays an error. | The results cover successful and unsuccessful login. |
| Generate only negative cases for a quantity field accepting whole numbers from 1 through 5. | Invalid data such as 0, 6 or a fraction appears. |
| Make it better. | The app asks for clarification or identifies its assumptions. |
| Select a model name that is not installed | A readable local model error appears. Restore the installed name afterwards. |
| Remove a required field or repeat an ID | Saving and export wait until you fix the row. |
| Edit a row, remove another, save and restart | History restores the reviewed rows. CSV matches the displayed values. |

## 7. Prepare for the viva

Explain why the plan and the case list use separate model calls. Show how Python rejects an unsupported priority, how the UI handles a stopped model, and where the saved review lives. Use one example of a case you personally corrected and explain your reasoning.

The app drafts manual tests. It does not execute them against a website. Validation checks structure and category coverage. A reviewer still has to judge whether expected behavior follows from the requirement. Similar cases with different titles can pass the duplicate check. Model speed depends on the computer and the selected model.
