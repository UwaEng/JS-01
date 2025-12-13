# Lora Protocol Design

Communication is split into **Control End**(DOM) and **Bot End**(SUB).

## Commands

All commands use standard ASCII encoding for readability (except for passing sensor data), and commands are upper-case. For simplicity, shortened commands to one character.

| **Command**   | **Meaning**    | **Orientation** | **Functionality**                                                                                                                                       | **Usage**                                                                  |
| ------------- | -------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `P`           | Ping           | Both            | Communication test, similar to three handshakes of the TCP protocol.<br/>If SUB receives `P1\n`, respond `P2\n`; if DOM receives `P2\n`, respond `P3\n` | `P1\n`<br/>`P2\n`<br/>`P3\n`                                               |
| `C`           | Copy           | Both            | When receiving any valid command from other end, send `C`+originalCmd, if return data expected, append ","+data, no newline in between                  | `C`+originalCmd+`\n`<br/>`C`+originalCmd+`,`+returnData+`\n`               |
| `E`           | Error          | Both            | Send to other end if invalid command is received                                                                                                        | `E`+invalidCmd+`\n`                                                        |
| `F`           | Fetch          | DOM to SUB      | Get data from bot(e.g. sensor data)                                                                                                                     | `F`+SNum+`\n`                                                              |
| `S`           | Set            | DOM to SUB      | Control bot modules (e.g. motors)                                                                                                                       | `S`+SNum+Oper+`\n`<br/>`S`+SNum1+Oper1+`,`+SNum2+Oper2+...+SNumn+Opern`\n` |
| `\n`(Newline) | End of command | -               | Every command ends with it                                                                                                                              | -                                                                          |

### SNum

As in "Serial Numbers", note it does not mean "serial" as in `RX` and `TX`, it's just Serial Numbers.

DOM should "promise" SUB (i.e. match in code) the SNums, SNums must be two characters long.

Recommend: moduleType+number

moduleType uses lowercase, e.g. `m` for motor.

number uses any character from `0-9` `a-z` `A-Z` (62 numbers must be enough, use `uint8` if that doesn't satisfy you).

### Oper

As in "Operations",

Also "promised", one character long.

Take motors for example, might use `0` and `1` for "off" and "on".

### List of SNum+Oper

Split by `,`, used to process simultaneous operations (e.g. left and right motors). Advised to first decode as a list of actual operations and execute one by one.

Passing in a list larger than 4 terms is not recommended, simultaneous operations is not promised in this case.

## Notices

Never, ever, even try to implement async communication, won't want your strings messed up, don't use your hair and stability to exchange for speed.

接收到Error时不建议自动重发，可能会出事。
When receiving an Error, it's not advised to resend command automatically, might result in issues.

No sensors for now, so Fetch could not be implemented.

Note: this is a translated version of [PKUS Uwa team docs on Yuque - Lora Protocol Design](https://pkuschool.yuque.com/vkrd4i/iybowe/utp43g4xchw67197), and might not be up to date.
