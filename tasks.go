package main

import (
	"os"
	"encoding/json"
	"errors"
	"fmt"
	"strings"
	"time"
	"strconv"
)

type Status string

const (
	StatusTodo       Status = "todo"
	StatusInProgress Status = "in-progress"
	StatusDone       Status = "done"
)

type Task struct {
	ID          int    `json:"id"`
	Description string `json:"description"`
	Status      Status `json:"status"`
	CreatedAt   string `json:"createdAt"`
	UpdatedAt   string `json:"updatedAt"`
}

var (
	ErrTaskNotFound     = errors.New("tarea no encontrada")
	ErrEmptyDescription = errors.New("la descripción no puede estar vacía")
	ErrInvalidStatus    = errors.New("estado inválido")
	ErrInvalidID        = errors.New("el id debe ser un entero positivo")
)

func newTimestamp() string {
	return time.Now().UTC().Format(time.RFC3339)
}

func nextID(tasks []Task) int {
	maxID := 0
	for _, t := range tasks {
		if t.ID > maxID {
			maxID = t.ID
		}
	}
	return maxID + 1
}

func findTaskIndex(tasks []Task, id int) int {
	for i, t := range tasks {
		if t.ID == id {
			return i
		}
	}
	return -1
}

func isValidStatus(s Status) bool {
	switch s {
	case StatusTodo, StatusInProgress, StatusDone:
		return true
	default:
		return false
	}
}

func ParseStatus(raw string) (Status, error) {
	s := Status(strings.ToLower(strings.TrimSpace(raw)))
	if !isValidStatus(s) {
		return "", fmt.Errorf("%w: %q (válidos: todo, in-progress, done)", ErrInvalidStatus, raw)
	}
	return s, nil
}

func CreateTask(tasks []Task, description string) (Task, []Task, error) {
	desc := strings.TrimSpace(description)
	if desc == "" {
		return Task{}, tasks, ErrEmptyDescription
	}

	now := newTimestamp()
	task := Task{
		ID:          nextID(tasks),
		Description: desc,
		Status:      StatusTodo,
		CreatedAt:   now,
		UpdatedAt:   now,
	}
	tasks = append(tasks, task)
	return task, tasks, nil
}

func UpdateTask(tasks []Task, id int, description string) ([]Task, error) {
	if id <= 0 {
		return tasks, fmt.Errorf("%w: %d", ErrInvalidID, id)
	}
	desc := strings.TrimSpace(description)
	if desc == "" {
		return tasks, ErrEmptyDescription
	}

	idx := findTaskIndex(tasks, id)
	if idx == -1 {
		return tasks, fmt.Errorf("%w: id %d", ErrTaskNotFound, id)
	}

	tasks[idx].Description = desc
	tasks[idx].UpdatedAt = newTimestamp()
	return tasks, nil
}

func DeleteTask(tasks []Task, id int) ([]Task, error) {
	if id <= 0 {
		return tasks, fmt.Errorf("%w: %d", ErrInvalidID, id)
	}
	idx := findTaskIndex(tasks, id)
	if idx == -1 {
		return tasks, fmt.Errorf("%w: id %d", ErrTaskNotFound, id)
	}
	return append(tasks[:idx], tasks[idx+1:]...), nil
}

func MarkTask(tasks []Task, id int, status Status) ([]Task, error) {
	if id <= 0 {
		return tasks, fmt.Errorf("%w: %d", ErrInvalidID, id)
	}
	if !isValidStatus(status) {
		return tasks, fmt.Errorf("%w: %q", ErrInvalidStatus, status)
	}
	idx := findTaskIndex(tasks, id)
	if idx == -1 {
		return tasks, fmt.Errorf("%w: id %d", ErrTaskNotFound, id)
	}
	tasks[idx].Status = status
	tasks[idx].UpdatedAt = newTimestamp()
	return tasks, nil
}

func MarkInProgress(tasks []Task, id int) ([]Task, error) {
	return MarkTask(tasks, id, StatusInProgress)
}

func MarkDone(tasks []Task, id int) ([]Task, error) {
	return MarkTask(tasks, id, StatusDone)
}

func FilterTasks(tasks []Task, status Status) ([]Task, error) {
	if status == "" {
		out := make([]Task, len(tasks))
		copy(out, tasks)
		return out, nil
	}
	if !isValidStatus(status) {
		return nil, fmt.Errorf("%w: %q", ErrInvalidStatus, status)
	}

	out := make([]Task, 0)
	for _, t := range tasks {
		if t.Status == status {
			out = append(out, t)
		}
	}
	return out, nil
}

type CommandName string

const(
	CmdAdd				CommandName = "add"
	CmdUpdate			CommandName = "update"
	CmdDelete			CommandName = "delete"
	CmdMarkInProgress	CommandName = "mark-in-progress"
	CmdMarkDone 		CommandName = "mark-done"
	CmdList				CommandName = "list"
)

type Command struct{
	Name 		CommandName
	ID			int
	Description string
	Status		Status
}

func ParseCLIArgs(args []string) (Command, error){
	if len(args) == 0 {
		return Command{}, fmt.Errorf("debes indicar un comando: add update, delete, mark-in-progress, mark-done, list")
	}

subcmd := strings.ToLower(strings.TrimSpace(args[0]))
	rest := args[1:]

	switch CommandName(subcmd) {
	case CmdAdd:
		if len(rest) != 1 {
			return Command{}, fmt.Errorf("uso: add \"<descripción>\"")
		}
		desc := strings.TrimSpace(rest[0])
		if desc == "" {
			return Command{}, ErrEmptyDescription
		}
		return Command{
			Name:        CmdAdd,
			Description: desc,
		}, nil
case CmdUpdate:
		if len(rest) != 2 {
			return Command{}, fmt.Errorf("uso: update <id> \"<descripción>\"")
		}
		id, err := parsePositiveID(rest[0])
		if err != nil {
			return Command{}, err
		}
		desc := strings.TrimSpace(rest[1])
		if desc == "" {
			return Command{}, ErrEmptyDescription
		}
		return Command{
			Name:        CmdUpdate,
			ID:          id,
			Description: desc,
		}, nil

		case CmdDelete:
		if len(rest) != 1 {
			return Command{}, fmt.Errorf("uso: delete <id>")
		}
		id, err := parsePositiveID(rest[0])
		if err != nil {
			return Command{}, err
		}
		return Command{
			Name: CmdDelete,
			ID:   id,
		}, nil

	case CmdMarkInProgress:
		if len(rest) != 1 {
			return Command{}, fmt.Errorf("uso: mark-in-progress <id>")
		}
		id, err := parsePositiveID(rest[0])
		if err != nil {
			return Command{}, err
		}
		return Command{
			Name: CmdMarkInProgress,
			ID:   id,
		}, nil

	case CmdMarkDone:
		if len(rest) != 1 {
			return Command{}, fmt.Errorf("uso: mark-done <id>")
		}
		id, err := parsePositiveID(rest[0])
		if err != nil {
			return Command{}, err
		}
		return Command{
			Name: CmdMarkDone,
			ID:   id,
		}, nil
		case CmdList:
		if len(rest) == 0 {
			return Command{
				Name:   CmdList,
				Status: "", // Tu FilterTasks devuelve todas las tareas cuando status == ""
			}, nil
		}
		if len(rest) == 1 {
			status, err := ParseStatus(rest[0]) // Reutiliza directamente tu función de tasks.go
			if err != nil {
				return Command{}, err
			}
			return Command{
				Name:   CmdList,
				Status: status,
			}, nil
		}
		return Command{}, fmt.Errorf("uso: list [todo|in-progress|done]")
		
		default:
		return Command{}, fmt.Errorf("comando desconocido %q (válidos: add, update, delete, mark-in-progress, mark-done, list)", subcmd)
	}
}

func parsePositiveID(raw string) (int, error) {
	trimmed := strings.TrimSpace(raw)
	id, err := strconv.Atoi(trimmed)
	if err != nil || id <= 0 {
		return 0, fmt.Errorf("%w: %q", ErrInvalidID, raw)
	}
	return id, nil
}

const defaultTasksFile = "tasks.json"
func loadTasks(path string) ([]Task, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return []Task{}, nil
		}
		return nil, fmt.Errorf("error leyendo %s: %w", path, err)
	}
if len(strings.TrimSpace(string(data))) == 0 {
		return []Task{}, nil
	}

	var tasks []Task
	if err := json.Unmarshal(data, &tasks); err != nil {
		return nil, fmt.Errorf("error parseando JSON en %s: %w", path, err)
	}
	if tasks == nil {
		tasks = []Task{}
	}
	return tasks, nil
}

func saveTasks(path string, tasks []Task) error {
	if tasks == nil {
		tasks = []Task{}
	}
	data, err := json.MarshalIndent(tasks, "", "  ")
	if err != nil {
		return fmt.Errorf("error serializando tareas a JSON: %w", err)
	}
	if err := os.WriteFile(path, data, 0644); err != nil {
		return fmt.Errorf("error guardando %s: %w", path, err)
	}
	return nil
}

func printTasks(tasks []Task) {
	if len(tasks) == 0 {
		fmt.Println("No tasks found.")
		return
	}
	for _, t := range tasks {
		fmt.Printf("[%d] %s | status: %s | createdAt: %s | updatedAt: %s\n",
			t.ID, t.Description, t.Status, t.CreatedAt, t.UpdatedAt)
	}
}

func main(){
	cmd, err := ParseCLIArgs(os.Args[1:])
	if err != nil {
		fmt.Fprintln(os.Stderr, "Error:", err)
		os.Exit(1)
	}
	tasks, err := loadTasks(defaultTasksFile)
	if err != nil {
		fmt.Fprintln(os.Stderr, "Error:", err)
		os.Exit(1)
	}
	switch cmd.Name {
	case CmdAdd:
		created, updatedTasks, err := CreateTask(tasks, cmd.Description)
		if err != nil {
			fmt.Println(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		if err := saveTasks(defaultTasksFile, updatedTasks); err != nil {
			fmt.Println(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		fmt.Printf("Task added successfully (ID: %d)\n", created.ID)
	}
	case CmdUpdate:
		updatedTasks, err := UpdateTask(tasks, cmd.ID, cmd.Description)
		if err != nil {
			fmt.Println(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		if err := saveTasks(defaultTasksFile, updatedTasks); err != nil {
			fmt.Println(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		fmt.Printf("Task updated successfully (ID: %d)\n", cmd.ID)
	case CmdDelete:
		updatedTasks, err := DeleteTask(tasks, cmd.ID)
		if err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		if err := saveTasks(defaultTasksFile, updatedTasks); err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		fmt.Printf("Task deleted successfully (ID: %d)\n", cmd.ID)
	case CmdMarkInProgress:
		updatedTasks, err := MarkInProgress(tasks, cmd.ID)
		if err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		if err := saveTasks(defaultTasksFile, updatedTasks); err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		fmt.Printf("Task marked as in-progress (ID: %d)\n", cmd.ID)
	case CmdMarkDone:
		updatedTasks, err := MarkDone(tasks, cmd.ID)
		if err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		if err := saveTasks(defaultTasksFile, updatedTasks); err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		fmt.Printf("Task marked as done (ID: %d)\n", cmd.ID)

	case CmdList:
		filtered, err := FilterTasks(tasks, cmd.Status)
		if err != nil {
			fmt.Fprintln(os.Stderr, "Error:", err)
			os.Exit(1)
		}
		printTasks(filtered)
	}
}
