package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"os"
)

// tasksFileName es el archivo donde se persisten las tareas. Se ubica en el
// directorio de trabajo actual, tal como exige la especificación.
const tasksFileName = "tasks.json"

// LoadTasks lee y deserializa la colección de tareas desde tasks.json.
//
// Si el archivo no existe, lo crea automáticamente con una estructura vacía
// ([]) y devuelve una lista vacía. Si el archivo está vacío o contiene JSON
// inválido, devuelve un error descriptivo en lugar de ocultar el fallo.
func LoadTasks() ([]Task, error) {
	data, err := os.ReadFile(tasksFileName)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			if err := SaveTasks([]Task{}); err != nil {
				return nil, fmt.Errorf("no se pudo crear %s: %w", tasksFileName, err)
			}
			return []Task{}, nil
		}
		return nil, fmt.Errorf("no se pudo leer %s: %w", tasksFileName, err)
	}

	if len(bytes.TrimSpace(data)) == 0 {
		return nil, fmt.Errorf("%s está vacío o no contiene un arreglo JSON válido", tasksFileName)
	}

	var tasks []Task
	if err := json.Unmarshal(data, &tasks); err != nil {
		return nil, fmt.Errorf("JSON inválido en %s: %w", tasksFileName, err)
	}

	// json.Unmarshal convierte un "null" en un slice nil; se normaliza a []
	// para que el resto del programa siempre reciba una colección utilizable.
	if tasks == nil {
		tasks = []Task{}
	}

	return tasks, nil
}

// SaveTasks serializa la colección de tareas y la escribe en tasks.json con
// formato legible (indentado). Si el archivo no existe, lo crea; si existe,
// lo reemplaza por completo.
func SaveTasks(tasks []Task) error {
	if tasks == nil {
		tasks = []Task{}
	}

	data, err := json.MarshalIndent(tasks, "", "  ")
	if err != nil {
		return fmt.Errorf("no se pudieron serializar las tareas: %w", err)
	}

	// Salto de línea final para que el archivo sea amigable con herramientas
	// de texto y control de versiones.
	data = append(data, '\n')

	if err := os.WriteFile(tasksFileName, data, 0o644); err != nil {
		return fmt.Errorf("no se pudo escribir %s: %w", tasksFileName, err)
	}

	return nil
}
