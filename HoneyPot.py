
import socket
import atexit

# Local IP/Port for the honeypot to listen on (TCP)
LHOST = '127.0.0.1'
LPORT = 2323

# Remote IP/Port to send the log data to (TCP)
RHOST = '127.0.0.1'
RPORT = 9000

# Banner displayed when connecting to the honeypot
BANNER = b'Ubuntu 14.04 LTS\nlogin:\n username: '

# Socket timeout in seconds
TIMEOUT = 10


def main():
    print('[*] Honeypot starting on ' + LHOST + ':' + str(LPORT))

    atexit.register(exit_handler)

    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((LHOST, LPORT))
    listener.listen(5)

    while True:
        (insock, address) = listener.accept()
        insock.settimeout(TIMEOUT)

        print(
            '[*] Honeypot connection from '
            + address[0] + ':'
            + str(address[1])
            + ' on port ' + str(LPORT)
        )

        try:
            insock.send(BANNER)

            data = []
            user = ""
            password = ""

            while True:
                user1 = insock.recv(1024)
                user += str(user1, "utf8")

                if str(user1, "utf8") == "\\":
                    break

            insock.send(b'\npassword: ')

            while True:
                password1 = insock.recv(1024)
                password += str(password1, "utf8")

                if str(password1, "utf8") == "\\":
                    break

            string = (
                '\nAlert!!! Your action has been reported {} | {}'
                .format(user, password)
            )

            msg = bytes(string, 'utf-8')
            insock.send(msg)

            print("Username: {} \n Password:{}".format(user, password))

        except socket.error as e:
            sendLog(address[0], 'Error: ' + str(e))

        else:
            sendLog(address[0], data)

        finally:
            insock.close()


def sendLog(fromip, message):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((RHOST, RPORT))

    # Make sure we send bytes
    s.send(
        (
            'IP:' + fromip
            + ' Port:' + str(LPORT)
            + ' | '
            + str(message).replace('\r\n', ' ')
        ).encode('utf-8')
    )

    s.close()


def exit_handler():
    print('\n[*] Honeypot is shutting down!')
    listener.close()


listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
