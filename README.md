# Downloads Cleanup

[English](README.en.md)

다운로드 폴더에서 파일을 어디로 옮길지 먼저 확인하십시오. 이 도구는 현재 폴더에 있는 파일만 검사합니다. 파일명 규칙을 먼저 적용한 뒤 확장자를 확인합니다. 지정한 파일 한 개만 기존 폴더로 옮깁니다. 삭제 기능은 없습니다.

## 30초 안에 예제 확인하기

저장소를 내려받은 폴더에서 아래 두 줄을 실행하십시오. 예제는 임시 폴더에 가상 파일을 만듭니다. 실제 다운로드 폴더에는 접근하지 않습니다.

```sh
tool=plugins/downloads-cleanup/scripts/main.py
python3 "$tool" example
```

```text
File | Destination | Reason
"note.txt" | - | review only
"report.png" | "Documents" | name
"research.pdf" | "Reading" | name
"sky.jpg" | "Pictures" | extension
Ready 3 | Review 1 | Moved 0 | Deleted 0
```

report.png는 이미지입니다. 파일명에 report가 있어서 Documents를 제안합니다. note.txt는 짧은 메모이므로 직접 확인하십시오.

## 설치하기

macOS 또는 Linux에서 Python 3.9 이상을 사용하십시오. Git으로 내려받거나 ZIP을 풀면 됩니다. 추가 패키지는 필요 없습니다. Codex에서도 아래 명령을 그대로 사용할 수 있습니다.

Claude Code에서 사용하려면 저장소 루트에서 다음 명령을 실행하십시오.

```sh
claude plugin marketplace add .
claude plugin install downloads-cleanup@downloads-cleanup-catalog
```

새 세션에서 `/downloads-cleanup:downloads-cleanup`을 입력한 뒤 "다운로드 폴더의 이동 계획을 보여 주세요"라고 요청하십시오. 설치한 플러그인을 중지하려면 Claude Code의 플러그인 메뉴에서 비활성화하십시오.

## 처음 설정하기

1. 예제에서 사용한 터미널에서 정리할 폴더를 지정하십시오. 해당 폴더가 이미 있어야 합니다.

```sh
python3 "$tool" setup --directory "$HOME/Downloads"
python3 "$tool" config
```

2. 처음 설정하면 `~/.config/downloads-cleanup/config.json`이 생깁니다. XDG_CONFIG_HOME을 지정했다면 해당 폴더 아래에 저장합니다. [예시 설정](config.example.json)을 참고하여 folders의 값을 실제 하위 폴더명으로 변경하십시오.
3. 계획을 확인하십시오.

```sh
python3 "$tool" preview
```

4. 실제로 옮길 때만 파일과 대상 폴더를 함께 지정하십시오. 아래 명령은 해당 파일과 폴더가 있고 계획과 일치할 때만 실행됩니다.

```sh
python3 "$tool" move --file="report.png" --to="Documents"
```

원래 위치로 옮기려면 같은 이름의 파일이 없는지 먼저 확인하십시오. 파일 관리자에서 파일을 상위 폴더로 옮기십시오.

## 설정 항목

폴더 경로는 명령 인자 `--directory`, 환경 변수 `DOWNLOADS_CLEANUP_DIRECTORY`, 사용자 설정, 기본값 순으로 선택합니다. 처음 setup에 지정한 경로를 저장합니다. 이후에는 설정 파일을 직접 수정하십시오.

| 항목 | 기본값 | 용도 |
|---|---|---|
| version | 1 | 설정 형식을 구분합니다. |
| directory | 홈 아래 Downloads | 파일을 확인할 폴더를 지정합니다. |
| folders | Documents, Pictures 등 | 분류별로 기존 하위 폴더를 지정합니다. |
| patterns | *report* 등 | 파일명과 일치하는 첫 규칙을 선택합니다. |
| extensions | png, csv 등 | 파일명 규칙이 없으면 확장자를 확인합니다. |

## 업데이트하기

Git으로 받았다면 저장소에서 `git pull --ff-only`를 실행하십시오. ZIP을 사용한다면 새 폴더에 압축을 푸십시오. 플러그인은 마켓플레이스를 갱신한 뒤 업데이트하십시오. 사용자 설정은 저장소 밖에 남습니다. 새 항목은 실행할 때 기본값으로 채웁니다. 기존 파일은 변경하지 않습니다. 다른 컴퓨터에서는 처음 한 번 그 컴퓨터의 경로를 지정하십시오.

## 자주 묻는 질문

**하위 폴더 안도 정리합니까?** 하위 폴더 내부, 숨김 파일, 심볼릭 링크는 제외합니다. 같은 이름의 대상 파일은 내용만 비교합니다.

**예제를 실행하면 파일이 옮겨집니까?** 예제와 preview는 계획만 표시합니다. 짧은 메모와 설치 파일은 직접 검토하십시오.

## 문제 해결

- missing folder가 표시되면 folders에 입력한 이름과 실제 폴더명을 비교하십시오.
- duplicate는 내용이 같은 파일입니다. conflict는 같은 이름의 다른 항목입니다. 둘 다 그대로 둡니다.
- 경로 오류가 표시되면 폴더가 있는지 확인하십시오. 새 터미널에서는 먼저 예제의 tool 변수를 다시 지정하십시오.
- 이동 오류가 표시되면 두 위치를 확인하십시오. 하드 링크를 지원하지 않는 디스크에서는 파일 관리자로 옮기십시오.

[참여 방법](CONTRIBUTING.md)과 [보안 안내](SECURITY.md)를 확인하십시오. [MIT](LICENSE) 조건을 따릅니다.
