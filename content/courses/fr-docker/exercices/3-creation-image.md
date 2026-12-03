---
title: "Activité 3 — Création d'image"
subtitle: "Écrire des Dockerfiles (Node, Alpine, Ubuntu, ViteJS multi-stage, Go multi-stage) et optimiser la taille des images"
type: "2_exercise"
level: 2
weight: 30
---

## 1. Hello world

- Créez un fichier `index.js` avec le contenu suivant :

```javascript
console.log("Hello exercice 1")
```

- Dans le même dossier, créez le fichier `Dockerfile`.
- À partir de l'image `node:latest`, ajoutez le fichier `index.js` dans le dossier `/app` du conteneur.
- Configurez le point d'entrée pour qu'il exécute `node /app/index.js`.
- Construisez l'image `act3_ex1:latest` et lancez-la.

---

## 2. Ping

L'image de base de ce `Dockerfile` sera `alpine`. Alpine utilise son propre gestionnaire de paquets (pas `apt-get`), l'[**Alpine Package Keeper (`apk`)**](https://wiki.alpinelinux.org/wiki/Alpine_Package_Keeper).

- En suivant la documentation officielle d'`apk`, mettez à jour la liste des paquets.
- On souhaite installer la commande `ping`.

{{< callout type="important" title="Réflexion" >}}
Quel paquet doit être ajouté pour avoir la commande `ping` ?
{{< /callout >}}

- Enfin, lancez le point d'entrée `ping google.com`.
- Cette image devra être nommée `act3_ex2`.

{{< callout type="important" title="Réflexion" >}}
Quelle taille fait l'image ?
{{< /callout >}}

Il est possible de réduire la taille de l'image en ajoutant la commande suivante :

```bash
rm -rf /var/cache/apk/*
```

{{< callout type="important" title="Réflexion" >}}
Que fait cette commande ? Pourquoi est-ce utile ? Quel gain cela offre-t-il ?
{{< /callout >}}

---

## 3. Mes outils

À partir de l'image `ubuntu`, installez votre éditeur de texte en ligne de commande préféré, et nommez cette image `helper/text-editor:1.0`.

{{< callout type="important" title="Réflexion" >}}
Comment tester cette image ?
{{< /callout >}}

Gardez bien cette image : *vous pourriez être amenés à l'utiliser de nouveau.*

---

## 4. Vite — Partie 1 : serveur ViteJS

Pour les prochains exercices, on va utiliser [ViteJS](https://vitejs.dev/), un outil de développement frontend.

Dans un nouveau dossier, créez un fichier `index.html` qui contiendra le code suivant :

```html
<!DOCTYPE html>
<html>
  <body>
    <div id="app">loading...</div>
    <script src="src/index.js" type="module"></script>
  </body>
</html>
```

Créez également un sous-dossier `src` qui contiendra le fichier `index.js` :

```javascript
document.querySelector('#app').innerHTML = `<h1>Hello!</h1>`
```

Pour servir ce fichier, créez un `Dockerfile` qui devra, à partir de `node`, installer globalement ViteJS puis lancer le projet avec la commande `vite`, ce qui démarrera le [serveur web intégré à ViteJS](https://vitejs.dev/config/server-options.html).

- Construisez l'image `act3_ex3` puis lancez-la avec la commande suivante :

```bash
docker run -it --rm -p 8000:5173 --name ex3_p1 act3_ex3
```

{{< callout type="important" title="Réflexion" >}}
Quelle taille fait l'image ?
{{< /callout >}}

---

## 5. Vite — Partie 2 : environnement de production

Cette fois-ci, on souhaite créer un environnement de production avec un serveur **Nginx**.

- Le serveur Nginx de Docker expose par défaut le port `80` et sert le dossier `/usr/share/nginx/html`.
- Créez une image Docker `act3_ex3_2` en **multi-stage** : le premier stage va reprendre le travail mais devra lancer la commande `vite build`, et le contenu généré devra être copié dans le second stage avec Nginx.

{{< callout type="important" title="Réflexion" >}}
Quelle taille fait maintenant l'image ?
{{< /callout >}}

---

## 6. Vite — Partie 3 : environnement de développement

Pour cette troisième partie, on souhaite avoir un environnement de développement viable avec ViteJS, qui nous permettra d'avoir toutes les fonctionnalités classiques de ViteJS (notamment le *hot-reload* avec un montage de volume).

- Adaptez la première partie pour pouvoir l'utiliser en environnement de développement.
- L'image devra s'appeler `act3_ex3_3`.

### Aller plus loin

L'image devra également prendre en compte le fait d'installer les paquets Node dont le projet serait dépendant à chaque lancement du conteneur.

---

## 7. Aller encore plus loin (images Go multi-stage)

Ci-dessous, on retrouve les 7 bouts de code (les 5 exercices et l'application client/serveur) utilisés pour l'[Activité 2](/courses/fr-docker/exercices/2-lancer-applications/).

Chaque projet contient un fichier `go.mod` qui contient :

```go
module act2

go 1.19
```

et un fichier `go.sum` **vide mais présent**.

Le langage Go est un langage **compilé**. Proposez un build **multi-stage** qui permet dans un premier temps de compiler avec `golang`, et dans un second temps de lancer les binaires avec `alpine`.

Pour compiler une application en Go, on peut lancer la commande :

```bash
go build -o executable app.go
```

### Exercice 1 — `app.go`

```go
package main

import "fmt"

func main() {
	fmt.Println("Hello activity 2")
}
```

### Exercice 2 — `app.go`

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	if len(os.Args) < 2 {
		fmt.Println("ERROR : ./app : Missing arg 1")
		fmt.Println("ARGS GIVEN:", os.Args)
		os.Exit(1)
	}
	fmt.Println("Hello", os.Args[1])
}
```

### Exercice 3 — `app.go`

```go
package main

import (
	"bufio"
	_ "embed"
	"fmt"
	"os"
)

const filename = "/data/motd.txt"

func main() {
	file, err := os.Open(filename)
	if err != nil {
		fmt.Println("ERROR", "impossible de trouver le fichier", filename, "dans le conteneur")
	}

	defer file.Close()

	fileScanner := bufio.NewScanner(file)
	fileScanner.Split(bufio.ScanLines)

	for fileScanner.Scan() {
		fmt.Println(fileScanner.Text())
	}
	if err = file.Close(); err != nil {
		fmt.Printf("Could not close the file due to this %s error \n", err)
	}
}
```

### Exercice 4 — `app.go`

```go
package main

import (
	_ "embed"
	"fmt"
	"net/http"
)

const HOST_AND_PORT = "0.0.0.0:9000"

func main() {
	http.HandleFunc("/", handler)

	fmt.Println("starting to listen on " + HOST_AND_PORT)
	http.ListenAndServe(HOST_AND_PORT, nil)
}

func handler(w http.ResponseWriter, req *http.Request) {
	fmt.Fprintf(w, "ex4: It works!\n")
}
```

### Exercice 5 — `app.go`

```go
package main

import (
	_ "embed"
	"fmt"
	"net/http"
	"os"
)

func main() {
	hostAndPort := getEnv("HOST_AND_PORT", "127.0.0.1:9000")
	http.HandleFunc("/", handler)
	fmt.Println("starting to listen container on " + hostAndPort)
	http.ListenAndServe(hostAndPort, nil)
}

func getEnv(key string, defaultValue string) string {
	val, ok := os.LookupEnv(key)
	if !ok {
		return defaultValue
	}
	return val
}

func handler(w http.ResponseWriter, req *http.Request) {
	fmt.Fprintf(w, "ex5: It works!\n")
}
```

### Exercice 6 — Client (`app.go`)

```go
package main

import (
	_ "embed"
	"fmt"
	"log"
	"net"
	"os"
	"time"
)

var myName = ""

func main() {
	myName, _ = os.Hostname()
	server := getEnv("SERVER", "0.0.0.0:9000")

	tcpAddr, err := net.ResolveTCPAddr("tcp", server)
	if err != nil {
		log.Fatal("ResolveTCPAddr failed:", err.Error())
		os.Exit(1)
	}

	conn, err := net.DialTCP("tcp", nil, tcpAddr)
	if err != nil {
		log.Fatal("Dial failed:", err.Error())
		os.Exit(1)
	}
	defer conn.Close()
	log.Printf("[Server %v started]", myName)

	for {
		log.Printf("Sending: PING %v", myName)
		_, err = conn.Write([]byte(fmt.Sprintf("PING: %v\n", myName)))
		if err != nil {
			log.Fatal("Write to server failed:", err.Error())
			os.Exit(1)
		}

		reply := make([]byte, 1024)
		_, err = conn.Read(reply)
		if err != nil {
			log.Fatal("Write to server failed:", err.Error())
			os.Exit(1)
		}

		log.Printf("Reply received: %v", string(reply))
		time.Sleep(5 * time.Second)
	}
}

func getEnv(key string, defaultValue string) string {
	val, ok := os.LookupEnv(key)
	if !ok {
		return defaultValue
	}
	return val
}
```

### Exercice 6 — Server (`app.go`)

```go
package main

import (
	"bufio"
	_ "embed"
	"fmt"
	"log"
	"net"
	"os"
	"strings"
)

var currentId = 1
var hostname = ""

func main() {
	hostAndPort := getEnv("HOST_AND_PORT", "0.0.0.0:9000")
	hostname, _ = os.Hostname()

	l, err := net.Listen("tcp", hostAndPort)
	if err != nil {
		return
	}
	defer l.Close()

	fmt.Println("starting server on " + hostAndPort)

	for {
		conn, err := l.Accept()
		if err != nil {
			return
		}
		go handleUserConnection(conn, currentId)
		currentId++
	}
}

func handleUserConnection(conn net.Conn, userId int) {
	defer log.Printf("#%v left", userId)
	defer conn.Close()
	log.Printf("#%v has joined", userId)
	for {
		userInput, err := bufio.NewReader(conn).ReadString('\n')
		userInput = strings.TrimSuffix(userInput, "\n")
		if err != nil {
			return
		}
		log.Printf("#%v   [IN]    %v", userId, userInput)
		log.Printf("#%v   [OUT]   PONG: %v", userId, hostname)

		conn.Write([]byte("PONG: " + hostname))
	}
}

func getEnv(key string, defaultValue string) string {
	val, ok := os.LookupEnv(key)
	if !ok {
		return defaultValue
	}
	return val
}
```
